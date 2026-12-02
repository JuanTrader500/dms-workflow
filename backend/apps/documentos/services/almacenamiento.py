"""Carga, validación y destrucción de documentos (RF-003, RF-006, RF-023, RN-016)."""

from __future__ import annotations

import hashlib

import filetype
from django.conf import settings
from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.core.enums import DOCUMENTOS_CLINICOS, DOCUMENTOS_EXTRAIBLES_IA, TipoDocumento
from apps.core.exceptions import DocumentoInvalido, DominioError
from apps.documentos.models import DocumentoSoporte

# MIME real -> extensión que usamos al almacenar (nunca se confía en la extensión del cliente).
MIMES_PERMITIDOS = {
    "application/pdf": ".pdf",
    "image/jpeg": ".jpg",
    "image/png": ".png",
}


def validar_archivo(archivo) -> str:
    """RF-003: valida tamaño (MAX_UPLOAD_MB) y MIME real con `filetype` (no solo la extensión).

    Solo PDF/JPG/PNG; si no, `DocumentoInvalido` (422). Devuelve el MIME detectado.
    """
    tamano = getattr(archivo, "size", None)
    if tamano is None:
        posicion = archivo.tell()
        archivo.seek(0, 2)
        tamano = archivo.tell()
        archivo.seek(posicion)
    if tamano <= 0:
        raise DocumentoInvalido("El archivo está vacío.")
    if tamano > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise DocumentoInvalido(f"El archivo supera el máximo de {settings.MAX_UPLOAD_MB} MB.")

    archivo.seek(0)
    cabecera = archivo.read(8192)
    archivo.seek(0)
    kind = filetype.guess(cabecera)
    if kind is None or kind.mime not in MIMES_PERMITIDOS:
        raise DocumentoInvalido()
    return kind.mime


def _hash_sha256(archivo) -> str:
    digest = hashlib.sha256()
    archivo.seek(0)
    for bloque in iter(lambda: archivo.read(65536), b""):
        digest.update(bloque)
    archivo.seek(0)
    return digest.hexdigest()


def guardar_documento(incapacidad, archivo, tipo_documento: str, usuario) -> DocumentoSoporte:
    """RF-003/RF-006: valida, calcula SHA-256, almacena, etiqueta y vincula al checklist."""
    if tipo_documento not in TipoDocumento.values:
        raise DominioError(f"Tipo de documento no válido: {tipo_documento}.")

    mime = validar_archivo(archivo)
    hash_sha256 = _hash_sha256(archivo)
    nombre_original = getattr(archivo, "name", "documento") or "documento"

    documento = DocumentoSoporte(
        incapacidad=incapacidad,
        nombre_archivo=nombre_original[:255],
        formato=mime,
        tipo_documento=tipo_documento,
        es_clinico=tipo_documento in DOCUMENTOS_CLINICOS,
        hash_sha256=hash_sha256,
        cargado_por=usuario if getattr(usuario, "pk", None) else None,
    )
    documento.archivo.save(nombre_original, archivo, save=False)
    documento.save()

    from apps.incapacidades.services.checklist import vincular_documento

    vincular_documento(incapacidad, documento)
    registrar(
        usuario=usuario,
        accion="CARGAR_DOCUMENTO",
        incapacidad=incapacidad,
        detalle={
            "documento": documento.pk,
            "tipo_documento": tipo_documento,
            "formato": mime,
            "es_clinico": documento.es_clinico,
            "hash_sha256": hash_sha256,
        },
    )
    return documento


def etiquetar_tipo(documento, tipo_documento: str, usuario) -> None:
    """RF-006: cambia el tipo (selecciona el esquema de extracción) y audita."""
    if tipo_documento not in TipoDocumento.values:
        raise DominioError(f"Tipo de documento no válido: {tipo_documento}.")
    anterior = documento.tipo_documento
    documento.tipo_documento = tipo_documento
    documento.es_clinico = tipo_documento in DOCUMENTOS_CLINICOS
    documento.save(update_fields=["tipo_documento", "es_clinico", "actualizado_en"])

    # RF-006/RN-016: si deja de ser extraíble (p. ej. pasa a historia clínica),
    # no debe conservarse una extracción previa asociada al documento.
    extraccion_invalidada = False
    if tipo_documento not in DOCUMENTOS_EXTRAIBLES_IA:
        from apps.ia.models import DatosExtraidos

        eliminados, _ = DatosExtraidos.objects.filter(documento=documento).delete()
        extraccion_invalidada = eliminados > 0

    from apps.incapacidades.services.checklist import vincular_documento

    vincular_documento(documento.incapacidad, documento)
    registrar(
        usuario=usuario,
        accion="ETIQUETAR_DOCUMENTO",
        incapacidad=documento.incapacidad,
        detalle={
            "documento": documento.pk,
            "de": anterior,
            "a": tipo_documento,
            "extraccion_invalidada": extraccion_invalidada,
        },
    )


def destruir_documentos_clinicos(incapacidad, usuario) -> int:
    """RF-023/RN-016: borra de forma NO recuperable los archivos clínicos.

    Sobrescribe el contenido con ceros y elimina el archivo del almacenamiento.
    """
    documentos = incapacidad.documentos.filter(es_clinico=True, destruido=False)
    destruidos = 0
    for documento in documentos:
        ruta = documento.archivo.name if documento.archivo else ""
        if ruta:
            almacenamiento = documento.archivo.storage
            try:
                tamano = almacenamiento.size(ruta)
            except FileNotFoundError:
                tamano = 0
            if tamano:
                with almacenamiento.open(ruta, "wb") as archivo:
                    archivo.write(b"\x00" * tamano)
            almacenamiento.delete(ruta)
        documento.destruido = True
        documento.fecha_destruccion = timezone.now()
        documento.save(update_fields=["destruido", "fecha_destruccion", "actualizado_en"])
        destruidos += 1

    if destruidos:
        registrar(
            usuario=usuario,
            accion="DESTRUIR_DOCUMENTOS_CLINICOS",
            incapacidad=incapacidad,
            detalle={"destruidos": destruidos},
        )
    return destruidos

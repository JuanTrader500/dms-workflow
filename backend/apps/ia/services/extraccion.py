"""Orquestación de la extracción con IA (RF-006, RF-007, RF-008, RNF-007)."""

from __future__ import annotations

from django.conf import settings

from apps.auditoria.services.registrar import registrar
from apps.core.enums import DOCUMENTOS_EXTRAIBLES_IA, EstadoCaso, EstadoValidacion
from apps.core.exceptions import IAIndisponible, IARespuestaInvalida
from apps.ia.models import DatosExtraidos
from apps.ia.schemas import ESQUEMAS_POR_TIPO
from apps.ia.services.consistencia import DatosIA, DatosRegistrados, comparar, decidir_estado
from apps.ia.services.normalizacion import preparar_para_ia
from apps.ia.services.uso import limite_excedido, registrar_uso
from apps.incapacidades.services.estados import cambiar_estado, es_transicion_valida


def _datos_registrados(incapacidad) -> DatosRegistrados:
    colaborador = incapacidad.colaborador
    return DatosRegistrados(
        nombre=colaborador.nombre,
        identificacion=colaborador.identificacion,
        fecha_inicio=incapacidad.fecha_inicio,
        fecha_fin=incapacidad.fecha_fin,
        dias=incapacidad.dias_incapacidad,
        entidad=incapacidad.entidad.nombre if incapacidad.entidad_id else None,
    )


def _marcar_manual(documento, motivo: str, usuario, estado=EstadoValidacion.VERIFICACION_MANUAL):
    datos, _ = DatosExtraidos.objects.get_or_create(
        documento=documento,
        defaults={"estado": estado, "confianza": 0.0, "discrepancias": []},
    )
    if datos.estado != EstadoValidacion.CONFIRMADO_MANUAL:
        datos.estado = estado
        datos.save(update_fields=["estado", "actualizado_en"])
    registrar(
        usuario=usuario,
        accion="EXTRACCION_IA_MANUAL",
        incapacidad=documento.incapacidad,
        detalle={"documento": documento.pk, "motivo": motivo},
    )
    return datos


def _leer_documento(documento) -> tuple[bytes, str]:
    if not documento.archivo:
        raise IARespuestaInvalida("El documento no tiene archivo almacenado.")
    with documento.archivo.open("rb") as archivo:
        return archivo.read(), documento.formato or "application/octet-stream"


def extraer_datos(documento, usuario=None) -> DatosExtraidos:
    """RF-006/007/008: extrae, compara y deja el caso en el estado correcto.

    Reglas duras:
    - Documento clínico o sin esquema: nunca se envía a la IA.
    - Sin cupo diario o IA caída: `VERIFICACION_MANUAL` sin perder datos.
    - Solo se persisten campos operativos declarados; jamás la respuesta cruda.
    """
    incapacidad = documento.incapacidad
    existente = getattr(documento, "datos_extraidos", None)
    if existente is not None and existente.estado == EstadoValidacion.CONFIRMADO_MANUAL:
        return existente
    if documento.es_clinico or documento.tipo_documento not in DOCUMENTOS_EXTRAIBLES_IA:
        return _marcar_manual(documento, "tipo_no_extraible", usuario)
    if documento.tipo_documento not in ESQUEMAS_POR_TIPO:
        return _marcar_manual(documento, "sin_esquema", usuario)
    if limite_excedido():
        return _marcar_manual(documento, "limite_diario", usuario)

    from apps.ia import gemini_client

    registrados = _datos_registrados(incapacidad)
    contexto = {
        "nombre_colaborador": registrados.nombre,
        "numero_identificacion": registrados.identificacion,
        "fecha_inicio": registrados.fecha_inicio,
        "fecha_fin": registrados.fecha_fin,
        "dias_incapacidad": registrados.dias,
        "entidad_emisora": registrados.entidad,
    }

    try:
        contenido, mime = _leer_documento(documento)
        contenido, mime = preparar_para_ia(
            contenido, mime, settings.IA_MAX_PAGINAS, settings.IA_MAX_LADO_PX
        )
        registrar_uso()
        resultado = gemini_client.obtener_extractor().extraer(
            contenido, mime, documento.tipo_documento, contexto=contexto
        )
    except (IAIndisponible, IARespuestaInvalida):
        return _marcar_manual(documento, "ia_no_disponible", usuario)
    except Exception:  # normalización de PDF/imagen u otro fallo inesperado del proveedor
        return _marcar_manual(documento, "error_extraccion", usuario)

    extraido = DatosIA(
        nombre_colaborador=resultado.datos.get("nombre_colaborador"),
        numero_identificacion=resultado.datos.get("numero_identificacion"),
        fecha_inicio=resultado.datos.get("fecha_inicio"),
        fecha_fin=resultado.datos.get("fecha_fin"),
        dias_incapacidad=resultado.datos.get("dias_incapacidad"),
        entidad_emisora=resultado.datos.get("entidad_emisora"),
    )
    consistencia = comparar(registrados, extraido)
    umbral = settings.IA_UMBRAL_CONFIANZA
    estado = decidir_estado(consistencia, resultado.confianza, umbral)
    if estado == EstadoValidacion.VALIDADO and consistencia.discrepancias:
        estado = EstadoValidacion.EN_REVISION

    datos, _ = DatosExtraidos.objects.update_or_create(
        documento=documento,
        defaults={
            "nombre_colaborador": extraido.nombre_colaborador,
            "numero_identificacion": extraido.numero_identificacion,
            "fecha_inicio": extraido.fecha_inicio,
            "fecha_fin": extraido.fecha_fin,
            "dias_incapacidad": extraido.dias_incapacidad,
            "entidad_emisora": extraido.entidad_emisora,
            "confianza": resultado.confianza,
            "estado": estado,
            "discrepancias": consistencia.discrepancias,
        },
    )

    if estado == EstadoValidacion.EN_REVISION and es_transicion_valida(
        incapacidad.estado, EstadoCaso.EN_REVISION_INCONSISTENCIA
    ):
        cambiar_estado(
            incapacidad,
            EstadoCaso.EN_REVISION_INCONSISTENCIA,
            usuario,
            "Discrepancia detectada por la IA (RF-008)",
        )
    elif estado == EstadoValidacion.VALIDADO:
        evaluar_caso(incapacidad, usuario)

    registrar(
        usuario=usuario,
        accion="EXTRACCION_IA",
        incapacidad=incapacidad,
        detalle={
            "documento": documento.pk,
            "estado": estado,
            "confianza": resultado.confianza,
            "discrepancias": [d["campo"] for d in consistencia.discrepancias],
            "campos_descartados": resultado.campos_descartados,
        },
    )
    return datos


def _documentos_extraibles(incapacidad):
    from apps.documentos.models import DocumentoSoporte

    return DocumentoSoporte.objects.filter(
        incapacidad=incapacidad,
        es_clinico=False,
        tipo_documento__in=ESQUEMAS_POR_TIPO,
    )


def evaluar_caso(incapacidad, usuario=None) -> str:
    """RF-008: caso `VALIDADA` si el checklist está completo y toda extracción es válida."""
    checklist = getattr(incapacidad, "checklist", None)
    if checklist is None or not checklist.completo:
        return incapacidad.estado

    documentos = _documentos_extraibles(incapacidad)
    if not documentos.exists():
        return incapacidad.estado
    for documento in documentos:
        datos = getattr(documento, "datos_extraidos", None)
        if datos is None or datos.estado not in {
            EstadoValidacion.VALIDADO,
            EstadoValidacion.CONFIRMADO_MANUAL,
        }:
            return incapacidad.estado

    if es_transicion_valida(incapacidad.estado, EstadoCaso.VALIDADA):
        cambiar_estado(incapacidad, EstadoCaso.VALIDADA, usuario, "Checklist y extracción válidos")
    return incapacidad.estado

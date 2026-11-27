"""Resolución de discrepancias bloqueadas (RF-008, decisión 11)."""

from __future__ import annotations

import datetime as dt

from django.core.exceptions import PermissionDenied
from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.core.enums import EstadoValidacion, RolUsuario
from apps.core.exceptions import DominioError
from apps.ia.models import DatosExtraidos
from apps.ia.services.extraccion import evaluar_caso

ACCIONES = {"corregir_registro", "marcar_extraido_erroneo"}


def _fecha(valor):
    if valor in (None, ""):
        return None
    if isinstance(valor, dt.date):
        return valor
    return dt.date.fromisoformat(str(valor))


def _corregir_registro(incapacidad, valores: dict, usuario) -> None:
    colaborador = incapacidad.colaborador
    campos_incapacidad = {}
    if "fecha_inicio" in valores:
        campos_incapacidad["fecha_inicio"] = _fecha(valores["fecha_inicio"])
    if "fecha_fin" in valores:
        campos_incapacidad["fecha_fin"] = _fecha(valores["fecha_fin"])
    if "dias_incapacidad" in valores:
        campos_incapacidad["dias_incapacidad"] = valores["dias_incapacidad"]
    if campos_incapacidad:
        for campo, valor in campos_incapacidad.items():
            setattr(incapacidad, campo, valor)
        incapacidad.save(update_fields=[*campos_incapacidad.keys(), "actualizado_en"])

    campos_colaborador = {}
    if "nombre_colaborador" in valores:
        campos_colaborador["nombre"] = valores["nombre_colaborador"]
    if "numero_identificacion" in valores:
        campos_colaborador["identificacion"] = valores["numero_identificacion"]
    if campos_colaborador:
        for campo, valor in campos_colaborador.items():
            setattr(colaborador, campo, valor)
        colaborador.save(update_fields=[*campos_colaborador.keys(), "actualizado_en"])

    if "entidad_emisora" in valores and valores["entidad_emisora"]:
        from apps.entidades.models import EntidadEPSARL

        entidad = EntidadEPSARL.objects.filter(nombre__iexact=valores["entidad_emisora"]).first()
        if entidad is not None:
            incapacidad.entidad = entidad
            incapacidad.save(update_fields=["entidad", "actualizado_en"])


def resolver_discrepancia(datos_extraidos, accion: str, valores: dict, usuario) -> None:
    """RF-008: confirma manualmente la resolución y libera el bloqueo si aplica.

    `corregir_registro` actualiza el registro con los valores indicados;
    `marcar_extraido_erroneo` descarta la extracción. Ambas exigen confirmación
    explícita, marcan `CONFIRMADO_MANUAL` y auditan.
    """
    if accion not in ACCIONES:
        raise DominioError(f"Acción de resolución no válida: {accion}.")
    if (
        usuario is not None
        and not usuario.is_superuser
        and usuario.rol != RolUsuario.AUXILIAR_ADMIN_PERSONAL
    ):
        raise PermissionDenied("Solo el auxiliar administrativo puede resolver discrepancias.")

    incapacidad = datos_extraidos.documento.incapacidad
    if accion == "corregir_registro":
        _corregir_registro(incapacidad, valores or {}, usuario)

    datos_extraidos.estado = EstadoValidacion.CONFIRMADO_MANUAL
    datos_extraidos.confirmado_por = usuario if getattr(usuario, "pk", None) else None
    datos_extraidos.confirmado_en = timezone.now()
    datos_extraidos.save(
        update_fields=["estado", "confirmado_por", "confirmado_en", "actualizado_en"]
    )

    otras = (
        DatosExtraidos.objects.filter(documento__incapacidad=incapacidad)
        .exclude(pk=datos_extraidos.pk)
        .filter(estado=EstadoValidacion.EN_REVISION)
    )
    if not otras.exists():
        evaluar_caso(incapacidad, usuario)

    registrar(
        usuario=usuario,
        accion="RESOLVER_DISCREPANCIA",
        incapacidad=incapacidad,
        detalle={
            "datos_extraidos": datos_extraidos.pk,
            "accion": accion,
            "campos": sorted((valores or {}).keys()),
        },
    )

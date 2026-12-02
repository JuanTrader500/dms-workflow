"""Checklist dinámico y completitud documental (RF-002, RF-004, RN-004)."""

from __future__ import annotations

from apps.auditoria.services.registrar import registrar
from apps.core.enums import EstadoCaso, EstadoItem
from apps.core.exceptions import TipoCasoNoReconocido
from apps.incapacidades.models import ChecklistDocumental, ItemChecklist, ReglaDocumental

from .estados import cambiar_estado, es_transicion_valida


def generar_checklist(incapacidad) -> ChecklistDocumental:
    """RF-002: crea el checklist desde `ReglaDocumental` del tipo de caso.

    Si el tipo no tiene reglas documentales lanza `TipoCasoNoReconocido` (RN-004).
    Es idempotente: volver a generarlo no duplica ítems.
    """
    reglas = list(ReglaDocumental.objects.filter(tipo_caso=incapacidad.tipo_caso))
    if not reglas:
        raise TipoCasoNoReconocido(
            f"El tipo de caso {incapacidad.tipo_caso} no tiene reglas documentales (RN-004)."
        )

    checklist, _ = ChecklistDocumental.objects.get_or_create(incapacidad=incapacidad)
    for regla in reglas:
        ItemChecklist.objects.get_or_create(
            checklist=checklist,
            tipo_requerido=regla.tipo_documento,
            defaults={"estado": EstadoItem.PENDIENTE},
        )
    return checklist


def vincular_documento(incapacidad, documento) -> None:
    """RF-003: marca como CARGADO el ítem del tipo y lo vincula al documento."""
    checklist = getattr(incapacidad, "checklist", None)
    if checklist is None:
        return
    items = checklist.items.filter(tipo_requerido=documento.tipo_documento)
    for item in items:
        item.estado = EstadoItem.CARGADO
        item.documento = documento
        item.save(update_fields=["estado", "documento", "actualizado_en"])


def _reglas_obligatorias(tipo_caso: str) -> set[str]:
    return set(
        ReglaDocumental.objects.filter(tipo_caso=tipo_caso, obligatorio=True).values_list(
            "tipo_documento", flat=True
        )
    )


def validar_completitud(incapacidad, usuario=None) -> list[dict]:
    """RF-004: devuelve los ítems faltantes y ajusta el estado del caso.

    - Incompleto: marca `checklist.completo=False` y pasa el caso a `DOC_INCOMPLETA`.
    - Completo: marca `checklist.completo=True` y devuelve el caso a `REGISTRADA` si
      estaba en `DOC_INCOMPLETA` (queda listo para la validación de IA, RF-008).
    """
    checklist = getattr(incapacidad, "checklist", None) or generar_checklist(incapacidad)
    obligatorios = _reglas_obligatorias(incapacidad.tipo_caso)

    faltantes = [
        {"item": item.pk, "tipo_requerido": item.tipo_requerido}
        for item in checklist.items.all()
        if item.estado == EstadoItem.PENDIENTE and item.tipo_requerido in obligatorios
    ]
    completo = not faltantes

    if checklist.completo != completo:
        checklist.completo = completo
        checklist.save(update_fields=["completo", "actualizado_en"])

    if completo:
        if incapacidad.estado == EstadoCaso.DOC_INCOMPLETA and es_transicion_valida(
            incapacidad.estado, EstadoCaso.REGISTRADA
        ):
            cambiar_estado(incapacidad, EstadoCaso.REGISTRADA, usuario, "Checklist completo")
    elif es_transicion_valida(incapacidad.estado, EstadoCaso.DOC_INCOMPLETA):
        cambiar_estado(incapacidad, EstadoCaso.DOC_INCOMPLETA, usuario, "Documentación incompleta")

    registrar(
        usuario=usuario,
        accion="VALIDAR_CHECKLIST",
        incapacidad=incapacidad,
        detalle={"completo": completo, "faltantes": [f["tipo_requerido"] for f in faltantes]},
    )

    if not completo:
        from apps.incapacidades.models import AvisoSubsanacion

        if not AvisoSubsanacion.objects.filter(incapacidad=incapacidad, numero=1).exists():
            from .subsanacion import emitir_aviso

            emitir_aviso(incapacidad, 1)
    return faltantes

"""Rechazo y resubsanación (RF-012, RN-009)."""

from __future__ import annotations

from apps.auditoria.services.registrar import registrar
from apps.core.enums import EstadoCaso
from apps.core.exceptions import DominioError, TransicionInvalida
from apps.incapacidades.services.estados import cambiar_estado, es_transicion_valida


def registrar_rechazo(incapacidad, causal: str, usuario) -> None:
    """RF-012: deja el caso en RECHAZADA y conserva la causal en la auditoría."""
    if not (causal or "").strip():
        raise DominioError("El rechazo requiere una causal (RF-012).")
    if incapacidad.estado == EstadoCaso.RECHAZADA:
        return
    if not es_transicion_valida(incapacidad.estado, EstadoCaso.RECHAZADA):
        raise TransicionInvalida(f"No se puede rechazar un caso en estado {incapacidad.estado}.")
    cambiar_estado(incapacidad, EstadoCaso.RECHAZADA, usuario, causal)
    registrar(
        usuario=usuario,
        accion="RECHAZO",
        incapacidad=incapacidad,
        detalle={"causal": causal},
    )


def resubsanar(incapacidad, usuario) -> None:
    """RF-012: vuelve a DOC_INCOMPLETA o VALIDADA según el checklist y la IA."""
    if incapacidad.estado != EstadoCaso.RECHAZADA:
        raise DominioError("Solo se puede resubsanar un caso RECHAZADA.")

    from apps.ia.services.extraccion import evaluar_caso
    from apps.incapacidades.services.checklist import validar_completitud

    faltantes = validar_completitud(incapacidad, usuario)
    if not faltantes:
        evaluar_caso(incapacidad, usuario)

    if incapacidad.estado == EstadoCaso.RECHAZADA:
        if not es_transicion_valida(EstadoCaso.RECHAZADA, EstadoCaso.DOC_INCOMPLETA):
            raise TransicionInvalida("No se puede reabrir el caso.")
        cambiar_estado(
            incapacidad,
            EstadoCaso.DOC_INCOMPLETA,
            usuario,
            "Resubsanación: documentación incompleta",
        )

    registrar(
        usuario=usuario,
        accion="RESUBSANAR",
        incapacidad=incapacidad,
        detalle={"estado_final": incapacidad.estado, "faltantes": len(faltantes)},
    )

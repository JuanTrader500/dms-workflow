"""Radicación y respuesta de la entidad (RF-010, RF-011, RN-006, RN-009)."""

from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.core.enums import EstadoCaso
from apps.core.exceptions import CasoBloqueado, DominioError
from apps.entidades.services.plazos import canal_transcripcion
from apps.incapacidades.services.estados import cambiar_estado
from apps.radicacion.models import Radicacion

RESPUESTAS = {
    "ACEPTADA": EstadoCaso.COBRADA,
    "PAGADA": EstadoCaso.PAGADA,
    "RECHAZADA": EstadoCaso.RECHAZADA,
}


def registrar_radicacion(
    incapacidad, fecha_radicacion, numero_radicado: str, evidencia, usuario
) -> Radicacion:
    """RF-010: exige checklist completo y caso VALIDADA; radica y pasa a TRANSCRITA."""
    checklist = getattr(incapacidad, "checklist", None)
    if checklist is None or not checklist.completo:
        raise CasoBloqueado(
            "No se puede radicar: el checklist documental está incompleto (RF-004)."
        )
    if incapacidad.estado == EstadoCaso.EN_REVISION_INCONSISTENCIA:
        raise CasoBloqueado("No se puede radicar hasta resolver la inconsistencia (RF-008).")
    if incapacidad.estado != EstadoCaso.VALIDADA:
        raise CasoBloqueado("Solo se puede radicar un caso VALIDADA (RF-008).")
    if evidencia is None:
        raise DominioError("La radicación requiere una evidencia (comprobante).")

    por_correo = bool(
        incapacidad.entidad_id and canal_transcripcion(incapacidad.entidad) == "CORREO"
    )
    with transaction.atomic():
        radicacion = Radicacion(
            incapacidad=incapacidad,
            fecha_radicacion=fecha_radicacion,
            numero_radicado=numero_radicado or "",
            por_correo=por_correo,
            registrado_por=usuario if getattr(usuario, "pk", None) else None,
        )
        radicacion.evidencia.save(
            getattr(evidencia, "name", "evidencia.pdf"), evidencia, save=False
        )
        radicacion.save()
        cambiar_estado(incapacidad, EstadoCaso.TRANSCRITA, usuario, "Radicación ante la entidad")
        registrar(
            usuario=usuario,
            accion="RADICAR",
            incapacidad=incapacidad,
            detalle={
                "radicacion": radicacion.pk,
                "numero_radicado": radicacion.numero_radicado,
                "por_correo": por_correo,
            },
        )
    return radicacion


def registrar_respuesta_entidad(radicacion, respuesta: str, usuario, causal: str = "") -> None:
    """RF-011: ACEPTADA => COBRADA, PAGADA => PAGADA, RECHAZADA => RECHAZADA con causal."""
    respuesta = (respuesta or "").upper()
    destino = RESPUESTAS.get(respuesta)
    if destino is None:
        raise DominioError(f"Respuesta de entidad no válida: {respuesta}.")
    if respuesta == "RECHAZADA" and not causal:
        raise DominioError("El rechazo requiere una causal (RF-012).")

    radicacion.respuesta_entidad = respuesta
    radicacion.causal_rechazo = causal or ""
    radicacion.fecha_respuesta = timezone.localdate()
    radicacion.save(
        update_fields=["respuesta_entidad", "causal_rechazo", "fecha_respuesta", "actualizado_en"]
    )

    incapacidad = radicacion.incapacidad
    if destino == EstadoCaso.PAGADA and incapacidad.estado == EstadoCaso.TRANSCRITA:
        # La máquina de estados (contrato congelado) exige pasar por COBRADA.
        cambiar_estado(incapacidad, EstadoCaso.COBRADA, usuario, "Respuesta de la entidad: PAGADA")
    cambiar_estado(incapacidad, destino, usuario, f"Respuesta de la entidad: {respuesta}")
    registrar(
        usuario=usuario,
        accion="RESPUESTA_ENTIDAD",
        incapacidad=incapacidad,
        detalle={"radicacion": radicacion.pk, "respuesta": respuesta, "causal": causal},
    )

"""Escalamiento a Cartera y Jurídica (RF-019, RF-020, RN-015)."""

from __future__ import annotations

from datetime import timedelta

from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.cobro.models import EscalamientoCartera, GestionJuridica
from apps.core.enums import DecisionFinal, EstadoCaso, RolUsuario
from apps.core.exceptions import DominioError
from apps.core.services import parametros
from apps.notificaciones.services.destinatarios import usuarios_por_roles
from apps.notificaciones.services.enviar import notificar


def escalar_a_cartera(hoy) -> int:
    """RF-019: casos con mora mayor al plazo configurado pasan a Cartera. Idempotente."""
    from apps.incapacidades.models import Incapacidad

    limite_dias = parametros.obtener_int("DIAS_ESCALAMIENTO_CARTERA", 180)
    fecha_limite = hoy - timedelta(days=limite_dias)
    candidatos = Incapacidad.objects.filter(
        estado__in=[EstadoCaso.TRANSCRITA, EstadoCaso.COBRADA],
        fecha_inicio_cobro__isnull=False,
        fecha_inicio_cobro__lte=fecha_limite,
        escalamiento_cartera__isnull=True,
    )
    cartera = usuarios_por_roles(RolUsuario.CARTERA)
    creados = 0
    for incapacidad in candidatos:
        escalamiento = EscalamientoCartera.objects.create(
            incapacidad=incapacidad,
            fecha_traslado=hoy,
        )
        if cartera:
            incapacidad.responsable_actual = cartera[0]
            incapacidad.save(update_fields=["responsable_actual", "actualizado_en"])
        notificar(
            cartera,
            f"El caso #{incapacidad.pk} fue escalado a Cartera por mora (RN-015).",
            incapacidad=incapacidad,
            asunto="Escalamiento a Cartera",
        )
        registrar(
            accion="ESCALAMIENTO_CARTERA",
            incapacidad=incapacidad,
            detalle={"escalamiento": escalamiento.pk, "dias": limite_dias},
        )
        creados += 1
    return creados


def escalar_a_juridica(escalamiento, usuario) -> None:
    """RF-020: Cartera marca gestión agotada y traslada a Jurídica."""
    if not escalamiento.gestion_agotada:
        raise DominioError("Debe marcar la gestión de Cartera como agotada antes de escalar.")
    if hasattr(escalamiento, "gestion_juridica"):
        raise DominioError("El caso ya fue trasladado a Jurídica.")
    gestion = GestionJuridica.objects.create(
        escalamiento=escalamiento,
        fecha_traslado=timezone.localdate(),
    )
    notificar(
        usuarios_por_roles(RolUsuario.JURIDICA),
        f"El caso #{escalamiento.incapacidad_id} pasó a gestión jurídica.",
        incapacidad=escalamiento.incapacidad,
        asunto="Traslado a Jurídica",
    )
    registrar(
        usuario=usuario,
        accion="ESCALAMIENTO_JURIDICA",
        incapacidad=escalamiento.incapacidad,
        detalle={"gestion": gestion.pk},
    )


def registrar_decision_final(gestion, decision: str, usuario) -> None:
    """RF-020: recuperar la cartera o dar de baja el caso."""
    if decision not in DecisionFinal.values:
        raise DominioError("La decisión final no es válida.")
    gestion.decision_final = decision
    gestion.save(update_fields=["decision_final", "actualizado_en"])
    escalamiento = gestion.escalamiento
    if decision == DecisionFinal.RECUPERAR:
        escalamiento.pago_recuperado = True
        escalamiento.save(update_fields=["pago_recuperado", "actualizado_en"])
    registrar(
        usuario=usuario,
        accion="DECISION_JURIDICA",
        incapacidad=escalamiento.incapacidad,
        detalle={"gestion": gestion.pk, "decision": decision},
    )

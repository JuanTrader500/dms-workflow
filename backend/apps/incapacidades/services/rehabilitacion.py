"""Concepto de rehabilitación (RF-015, RN-014)."""

from __future__ import annotations

from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.core.enums import ResultadoConcepto, RolUsuario
from apps.core.exceptions import DominioError
from apps.incapacidades.models import ConceptoRehabilitacion
from apps.notificaciones.services.destinatarios import (
    destinatarios_del_caso,
    usuarios_por_roles,
)
from apps.notificaciones.services.enviar import notificar

DIA_LIMITE_CONCEPTO = 150


def registrar_concepto(incapacidad, fecha_emision, resultado, usuario):
    """RF-015: registra el concepto; si llega antes del día 150 deja constancia de remisión al AFP."""
    if resultado not in ResultadoConcepto.values:
        raise DominioError("El resultado del concepto debe ser FAVORABLE o DESFAVORABLE.")
    if fecha_emision < incapacidad.fecha_inicio:
        raise DominioError("El concepto no puede ser anterior al inicio de la incapacidad.")

    dia = (fecha_emision - incapacidad.fecha_inicio).days + 1
    fecha_remision_afp = timezone.localdate() if dia < DIA_LIMITE_CONCEPTO else None
    concepto, _ = ConceptoRehabilitacion.objects.update_or_create(
        incapacidad=incapacidad,
        defaults={
            "fecha_emision": fecha_emision,
            "resultado": resultado,
            "fecha_remision_afp": fecha_remision_afp,
        },
    )
    from apps.core.enums import TipoAlerta
    from apps.incapacidades.models import AlertaPlazo

    AlertaPlazo.objects.filter(
        incapacidad=incapacidad, tipo=TipoAlerta.REHABILITACION, atendida=False
    ).update(atendida=True)
    registrar(
        usuario=usuario,
        accion="CONCEPTO_REHABILITACION",
        incapacidad=incapacidad,
        detalle={
            "resultado": resultado,
            "fecha_emision": str(fecha_emision),
            "dia": dia,
            "remitido_afp": bool(fecha_remision_afp),
        },
    )
    return concepto


def notificar_incumplimiento(incapacidad) -> None:
    """RF-015: sin concepto al día 150 => notifica a EPS, ARL, AFP y trabajador."""
    destinatarios = destinatarios_del_caso(incapacidad)
    destinatarios += usuarios_por_roles(RolUsuario.LIDER, RolUsuario.JURIDICA)
    notificar(
        destinatarios,
        f"El caso #{incapacidad.pk} alcanzó el día 150 sin concepto de rehabilitación "
        "(RN-014). Solicite el concepto a la EPS/ARL/AFP.",
        incapacidad=incapacidad,
        asunto="Concepto de rehabilitación pendiente",
    )
    registrar(
        accion="REHABILITACION_INCUMPLIDA",
        incapacidad=incapacidad,
        detalle={"dia": DIA_LIMITE_CONCEPTO},
    )

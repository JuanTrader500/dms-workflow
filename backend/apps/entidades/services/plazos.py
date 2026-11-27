"""Asociación de entidad y cálculo del plazo de transcripción (RF-009, RN-006, RN-007)."""

from __future__ import annotations

from datetime import date, timedelta

from apps.auditoria.services.registrar import registrar
from apps.core.exceptions import PlazoNoParametrizado
from apps.entidades.models import PlazoTranscripcion


def _plazo(entidad, tipo_caso) -> PlazoTranscripcion | None:
    return (
        PlazoTranscripcion.objects.filter(entidad=entidad, tipo_caso=tipo_caso).first()
        or PlazoTranscripcion.objects.filter(entidad=entidad, tipo_caso__isnull=True).first()
    )


def calcular_fecha_limite(incapacidad) -> date:
    """RF-009/RN-007: `fecha_inicio + plazo_dias` según entidad y tipo de caso."""
    if not incapacidad.entidad_id:
        raise PlazoNoParametrizado("El caso no tiene entidad asociada.")
    plazo = _plazo(incapacidad.entidad, incapacidad.tipo_caso)
    if plazo is None:
        raise PlazoNoParametrizado(
            f"La entidad {incapacidad.entidad} no tiene plazo para {incapacidad.tipo_caso}."
        )
    return incapacidad.fecha_inicio + timedelta(days=plazo.plazo_dias)


def asociar_entidad(incapacidad, entidad, usuario) -> None:
    """RF-009: asigna la entidad, calcula y guarda la fecha límite, y audita."""
    incapacidad.entidad = entidad
    incapacidad.fecha_limite_transcripcion = calcular_fecha_limite(incapacidad)
    incapacidad.save(update_fields=["entidad", "fecha_limite_transcripcion", "actualizado_en"])
    registrar(
        usuario=usuario,
        accion="ASOCIAR_ENTIDAD",
        incapacidad=incapacidad,
        detalle={
            "entidad": entidad.pk,
            "fecha_limite_transcripcion": incapacidad.fecha_limite_transcripcion.isoformat(),
        },
    )


def canal_transcripcion(entidad) -> str:
    """RN-006: 'CORREO' para SOS/Sanitas/Famisanar; 'PORTAL' para el resto."""
    return "CORREO" if entidad.transcripcion_por_correo else "PORTAL"

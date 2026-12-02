"""Alertas de plazo y umbrales (RF-013, RF-014, RN-007, RN-014)."""

from __future__ import annotations

from datetime import timedelta

from apps.auditoria.services.registrar import registrar
from apps.core.enums import EstadoCaso, TipoAlerta
from apps.core.services import parametros
from apps.incapacidades.models import AlertaPlazo, ConceptoRehabilitacion, Incapacidad
from apps.incapacidades.services.rehabilitacion import notificar_incumplimiento

ESTADOS_SIN_TRANSCRIBIR = [
    EstadoCaso.REGISTRADA,
    EstadoCaso.DOC_INCOMPLETA,
    EstadoCaso.PENDIENTE_DECISION_ADMIN,
    EstadoCaso.EN_REVISION_INCONSISTENCIA,
    EstadoCaso.VALIDADA,
]
ESTADOS_ACTIVOS_UMBRAL = [
    EstadoCaso.REGISTRADA,
    EstadoCaso.DOC_INCOMPLETA,
    EstadoCaso.PENDIENTE_DECISION_ADMIN,
    EstadoCaso.EN_REVISION_INCONSISTENCIA,
    EstadoCaso.VALIDADA,
    EstadoCaso.TRANSCRITA,
    EstadoCaso.COBRADA,
]


def generar_alertas_transcripcion(hoy) -> int:
    """RF-013: alerta para casos que vencen dentro de la ventana configurada. Idempotente."""
    dias_ventana = parametros.obtener_int("DIAS_ALERTA_PREVIA_TRANSCRIPCION", 5)
    limite = hoy + timedelta(days=dias_ventana)
    candidatos = Incapacidad.objects.filter(
        estado__in=ESTADOS_SIN_TRANSCRIBIR,
        fecha_limite_transcripcion__isnull=False,
        fecha_limite_transcripcion__lte=limite,
    )
    creadas = 0
    for incapacidad in candidatos:
        alerta, nueva = AlertaPlazo.objects.get_or_create(
            incapacidad=incapacidad,
            tipo=TipoAlerta.VENCIMIENTO_TRANSCRIPCION,
            umbral_dias=dias_ventana,
            defaults={
                "mensaje": (
                    f"Transcripción vence el {incapacidad.fecha_limite_transcripcion} "
                    f"(ventana de {dias_ventana} días)"
                )
            },
        )
        if nueva:
            creadas += 1
            registrar(
                accion="ALERTA_TRANSCRIPCION",
                incapacidad=incapacidad,
                detalle={
                    "alerta": alerta.pk,
                    "fecha_limite": str(incapacidad.fecha_limite_transcripcion),
                },
            )
    return creadas


def generar_alertas_umbral(hoy) -> int:
    """RF-014: una alerta por cada umbral (90/120/150/180) alcanzado. Idempotente."""
    umbrales = parametros.obtener_lista_int("UMBRALES_DIAS", [90, 120, 150, 180])
    creadas = 0
    for umbral in umbrales:
        fecha_inicio = hoy - timedelta(days=umbral - 1)
        candidatos = Incapacidad.objects.filter(
            estado__in=ESTADOS_ACTIVOS_UMBRAL, fecha_inicio=fecha_inicio
        )
        for incapacidad in candidatos:
            alerta, nueva = AlertaPlazo.objects.get_or_create(
                incapacidad=incapacidad,
                tipo=TipoAlerta.UMBRAL_DIAS,
                umbral_dias=umbral,
                defaults={"mensaje": f"La incapacidad alcanzó {umbral} días (RN-014)"},
            )
            if nueva:
                creadas += 1
                registrar(
                    accion="ALERTA_UMBRAL",
                    incapacidad=incapacidad,
                    detalle={"alerta": alerta.pk, "umbral": umbral},
                )
            if (
                umbral == 150
                and not ConceptoRehabilitacion.objects.filter(incapacidad=incapacidad).exists()
            ):
                _, nueva_rehab = AlertaPlazo.objects.get_or_create(
                    incapacidad=incapacidad,
                    tipo=TipoAlerta.REHABILITACION,
                    umbral_dias=150,
                    defaults={
                        "mensaje": "Concepto de rehabilitación pendiente al día 150 (RN-014)"
                    },
                )
                if nueva_rehab:
                    creadas += 1
                    notificar_incumplimiento(incapacidad)
    return creadas

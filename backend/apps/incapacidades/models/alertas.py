"""Avisos de subsanación y alertas de plazo (RF-005, RF-013, RF-014)."""

from django.db import models
from django.db.models import Q

from apps.core.enums import TipoAlerta
from apps.core.models import ModeloBase

from .incapacidad import Incapacidad


class AvisoSubsanacion(ModeloBase):
    """Máximo dos avisos por caso (RN-005, diagrama: 0..2)."""

    incapacidad = models.ForeignKey(Incapacidad, on_delete=models.CASCADE, related_name="avisos")
    numero = models.PositiveSmallIntegerField()
    fecha_envio = models.DateField()
    fecha_limite = models.DateField()
    respondido = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["incapacidad", "numero"], name="uq_aviso_numero"),
            models.CheckConstraint(condition=Q(numero__in=[1, 2]), name="ck_aviso_numero"),
        ]


class AlertaPlazo(ModeloBase):
    incapacidad = models.ForeignKey(Incapacidad, on_delete=models.CASCADE, related_name="alertas")
    tipo = models.CharField(max_length=30, choices=TipoAlerta.choices)
    umbral_dias = models.PositiveIntegerField(null=True, blank=True)
    fecha_generacion = models.DateTimeField(auto_now_add=True)
    atendida = models.BooleanField(default=False)
    mensaje = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-fecha_generacion"]
        constraints = [
            # Idempotencia de los jobs: una alerta por (caso, tipo, umbral)
            models.UniqueConstraint(
                fields=["incapacidad", "tipo", "umbral_dias"], name="uq_alerta_caso_tipo_umbral"
            ),
        ]

"""Caso de incapacidad (RF-001)."""

from django.conf import settings
from django.db import models
from django.db.models import F, Q

from apps.core.enums import CanalRecepcion, EstadoCaso, TipoCaso
from apps.core.models import ModeloBase


class Incapacidad(ModeloBase):
    colaborador = models.ForeignKey(
        "usuarios.Colaborador", on_delete=models.PROTECT, related_name="incapacidades"
    )
    entidad = models.ForeignKey(
        "entidades.EntidadEPSARL",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="incapacidades",
    )
    responsable_actual = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="casos_a_cargo",
    )
    tipo_caso = models.CharField(max_length=30, choices=TipoCaso.choices)
    canal = models.CharField(max_length=30, choices=CanalRecepcion.choices)
    estado = models.CharField(
        max_length=30, choices=EstadoCaso.choices, default=EstadoCaso.REGISTRADA, db_index=True
    )
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(null=True, blank=True)
    dias_incapacidad = models.PositiveIntegerField(null=True, blank=True)
    fecha_expedicion = models.DateField(null=True, blank=True)
    fecha_remision = models.DateField(null=True, blank=True)
    remision_tardia = models.BooleanField(default=False)
    fecha_limite_transcripcion = models.DateField(null=True, blank=True)
    fecha_inicio_cobro = models.DateField(
        null=True, blank=True, help_text="Primer requerimiento persuasivo (RN-015)"
    )

    class Meta:
        ordering = ["-creado_en"]
        verbose_name_plural = "incapacidades"
        constraints = [
            models.CheckConstraint(
                condition=Q(fecha_fin__isnull=True) | Q(fecha_fin__gte=F("fecha_inicio")),
                name="ck_incapacidad_fechas",
            )
        ]

    def calcular_dias_transcurridos(self, hoy) -> int:
        return (hoy - self.fecha_inicio).days + 1

    def __str__(self):
        return f"Caso {self.pk} - {self.colaborador.nombre} ({self.estado})"

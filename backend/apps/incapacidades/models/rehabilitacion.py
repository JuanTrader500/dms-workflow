"""Concepto de rehabilitación (RF-015, RN-014)."""

from django.db import models

from apps.core.enums import ResultadoConcepto
from apps.core.models import ModeloBase

from .incapacidad import Incapacidad


class ConceptoRehabilitacion(ModeloBase):
    incapacidad = models.OneToOneField(
        Incapacidad, on_delete=models.CASCADE, related_name="concepto_rehabilitacion"
    )
    fecha_emision = models.DateField()
    resultado = models.CharField(max_length=15, choices=ResultadoConcepto.choices)
    fecha_remision_afp = models.DateField(null=True, blank=True)

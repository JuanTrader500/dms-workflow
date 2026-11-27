"""Reglas documentales y checklist del caso (RF-002, RF-004, RN-004)."""

from django.db import models

from apps.core.enums import EstadoItem, TipoCaso, TipoDocumento
from apps.core.models import ModeloBase

from .incapacidad import Incapacidad


class ReglaDocumental(ModeloBase):
    """Tabla de documentos requeridos por tipo de caso (RN-004). Editable."""

    tipo_caso = models.CharField(max_length=30, choices=TipoCaso.choices)
    tipo_documento = models.CharField(max_length=30, choices=TipoDocumento.choices)
    obligatorio = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tipo_caso", "tipo_documento"], name="uq_regla_documental"
            )
        ]


class ChecklistDocumental(ModeloBase):
    incapacidad = models.OneToOneField(
        Incapacidad, on_delete=models.CASCADE, related_name="checklist"
    )
    completo = models.BooleanField(default=False)


class ItemChecklist(ModeloBase):
    checklist = models.ForeignKey(
        ChecklistDocumental, on_delete=models.CASCADE, related_name="items"
    )
    tipo_requerido = models.CharField(max_length=30, choices=TipoDocumento.choices)
    estado = models.CharField(
        max_length=10, choices=EstadoItem.choices, default=EstadoItem.PENDIENTE
    )
    documento = models.ForeignKey(
        "documentos.DocumentoSoporte",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="items",
    )

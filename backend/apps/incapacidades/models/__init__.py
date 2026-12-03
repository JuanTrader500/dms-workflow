"""Modelos del núcleo del dominio, un archivo por responsabilidad.

Este paquete reemplaza al antiguo `models.py` y mantiene las mismas clases y
nombres públicos (los imports y las migraciones no cambian).
"""

from .alertas import AlertaPlazo, AvisoSubsanacion
from .checklist import ChecklistDocumental, ItemChecklist, ReglaDocumental
from .incapacidad import Incapacidad
from .rehabilitacion import ConceptoRehabilitacion

__all__ = [
    "AlertaPlazo",
    "AvisoSubsanacion",
    "ChecklistDocumental",
    "ConceptoRehabilitacion",
    "Incapacidad",
    "ItemChecklist",
    "ReglaDocumental",
]

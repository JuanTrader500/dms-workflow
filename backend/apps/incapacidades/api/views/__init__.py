"""Vistas de la app, un archivo por recurso (Fase 0).

`urls.py` sigue importando desde este paquete, de modo que las rutas y los
basenames no cambian.
"""

from .alertas import AlertaViewSet, ReglaDocumentalViewSet
from .incapacidades import IncapacidadViewSet

__all__ = ["AlertaViewSet", "IncapacidadViewSet", "ReglaDocumentalViewSet"]

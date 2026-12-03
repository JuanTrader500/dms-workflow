"""Job de alertas por umbral de días (RF-014/RF-015). Propiedad del Frente H."""

from __future__ import annotations

import logging
from datetime import date

from django.utils import timezone

log = logging.getLogger(__name__)


def _hoy() -> date:
    return timezone.localdate()


def alertas_umbral_dias() -> None:
    """RF-014: alerta al alcanzar 90/120/150/180 días de incapacidad."""
    from apps.incapacidades.services.alertas import generar_alertas_umbral

    generadas = generar_alertas_umbral(_hoy())
    log.info("[job] alertas_umbral_dias: %s alertas", generadas)

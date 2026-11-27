"""Job de alertas de vencimiento de transcripción (RF-013). Propiedad del Frente H."""

from __future__ import annotations

import logging
from datetime import date

from django.utils import timezone

log = logging.getLogger(__name__)


def _hoy() -> date:
    return timezone.localdate()


def alertas_transcripcion() -> None:
    """RF-013: genera alertas para casos próximos a vencer la transcripción."""
    from apps.incapacidades.services.alertas import generar_alertas_transcripcion

    generadas = generar_alertas_transcripcion(_hoy())
    log.info("[job] alertas_transcripcion: %s alertas", generadas)

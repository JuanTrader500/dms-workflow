"""Job de reporte mensual de ausentismo (RF-021). Se completa en Fase 3."""

from __future__ import annotations

import logging

log = logging.getLogger(__name__)


def reporte_ausentismo() -> None:
    """RF-021 (Fase 3): el día 1 de cada mes genera el reporte del mes anterior."""
    log.info("[job] reporte_ausentismo (pendiente T-38)")

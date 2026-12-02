"""Job de reporte mensual de ausentismo (RF-021)."""

from __future__ import annotations

import logging
from datetime import timedelta

from django.utils import timezone

log = logging.getLogger(__name__)


def reporte_ausentismo() -> None:
    """RF-021: el día 1 de cada mes genera y envía el reporte del mes anterior."""
    from apps.reportes.services.ausentismo import enviar_a_sgsst, generar_reporte

    hoy = timezone.localdate()
    periodo = (hoy.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    reporte = generar_reporte(periodo)
    enviar_a_sgsst(reporte)
    log.info("[job] reporte_ausentismo: %s", periodo)

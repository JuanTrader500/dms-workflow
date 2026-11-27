"""Job de plazos de subsanación (RF-005). Se completa en Fase 3."""

from __future__ import annotations

import logging
from datetime import date

from django.utils import timezone

log = logging.getLogger(__name__)


def _hoy() -> date:
    return timezone.localdate()


def plazo_subsanacion() -> None:
    """RF-005: aviso 1 vencido => aviso 2; aviso 2 vencido => decisión administrativa (Fase 3)."""
    from apps.incapacidades.services.subsanacion import procesar_plazos_vencidos

    procesados = procesar_plazos_vencidos(_hoy())
    log.info("[job] plazo_subsanacion: %s casos procesados", procesados)

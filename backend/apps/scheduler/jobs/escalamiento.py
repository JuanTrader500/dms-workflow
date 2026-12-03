"""Job de escalamiento a Cartera (RF-019)."""

from __future__ import annotations

import logging
from datetime import date

from django.utils import timezone

log = logging.getLogger(__name__)


def _hoy() -> date:
    return timezone.localdate()


def escalamiento_cartera() -> None:
    """RF-019: traslada a Cartera los casos con mora superior al plazo configurado."""
    from apps.cobro.services.escalamiento import escalar_a_cartera

    creados = escalar_a_cartera(_hoy())
    log.info("[job] escalamiento_cartera: %s casos", creados)

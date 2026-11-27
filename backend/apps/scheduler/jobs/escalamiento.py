"""Job de escalamiento a Cartera (RF-019, post-MVP)."""

from __future__ import annotations

import logging

log = logging.getLogger(__name__)


def escalamiento_cartera() -> None:
    """RF-019 (post-MVP): traslado a Cartera por mora."""
    log.info("[job] escalamiento_cartera (pendiente T-46)")

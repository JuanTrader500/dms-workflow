"""Cobro persuasivo (RF-018, RN-011, RN-015). POST-MVP."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from apps.cobro.models import RequerimientoCobro


def registrar_requerimiento(
    incapacidad, fundamento_hecho: str, fundamento_derecho: str, usuario
) -> RequerimientoCobro:
    """RF-018: registra el requerimiento 1 o 2 (mínimo dos antes de escalar). El primero fija fecha_inicio_cobro."""
    raise NotImplementedError("T-46")

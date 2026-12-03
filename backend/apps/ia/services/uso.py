"""Control de uso diario de la API gratuita (RNF-007)."""

from __future__ import annotations

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

PREFIJO = "dms:ia:uso:"
TTL = 2 * 24 * 60 * 60


def _clave() -> str:
    return f"{PREFIJO}{timezone.localdate().isoformat()}"


def usados_hoy() -> int:
    return int(cache.get(_clave(), 0) or 0)


def registrar_uso() -> int:
    """Incrementa el contador diario (caché). Devuelve el total del día."""
    clave = _clave()
    cache.add(clave, 0, timeout=TTL)
    try:
        return int(cache.incr(clave))
    except ValueError:  # la entrada expiró entre add e incr
        cache.set(clave, 1, timeout=TTL)
        return 1


def limite_excedido() -> bool:
    """True si se alcanzó IA_LIMITE_DIARIO => modo manual con mensaje claro."""
    return usados_hoy() >= settings.IA_LIMITE_DIARIO


def estado_ia() -> dict:
    """Para GET /ia/estado/: {proveedor, disponible, usados_hoy, limite}."""
    proveedor = settings.IA_PROVEEDOR
    disponible = proveedor == "fake" or bool(settings.GEMINI_API_KEY)
    disponible = disponible and not limite_excedido()
    return {
        "proveedor": proveedor,
        "modelo": settings.GEMINI_MODEL,
        "disponible": disponible,
        "modo_manual": not disponible,
        "usados_hoy": usados_hoy(),
        "limite": settings.IA_LIMITE_DIARIO,
        "umbral_confianza": settings.IA_UMBRAL_CONFIANZA,
    }

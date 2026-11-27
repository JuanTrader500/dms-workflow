"""Acceso tipado a ParametroSistema con caché corta (efecto ≤ 5 min, RNF-008)."""

from __future__ import annotations

from django.core.cache import cache

TTL_SEGUNDOS = 300
_PREFIJO = "dms:parametro:"
_CLAVE_FESTIVOS = "dms:festivos"


def _leer(clave: str) -> str | None:
    llave = f"{_PREFIJO}{clave}"
    enviado, valor = cache.get(llave, (False, None))
    if enviado:
        return valor or None
    from apps.core.models import ParametroSistema

    valor = ParametroSistema.objects.filter(clave=clave).values_list("valor", flat=True).first()
    cache.set(llave, (True, valor), TTL_SEGUNDOS)
    return valor or None


def invalidar(clave: str | None = None) -> None:
    """Invalida la caché de un parámetro (o de todos) tras una edición de configuración."""
    if clave is None:
        from apps.core.models import ParametroSistema

        cache.delete_many(
            [f"{_PREFIJO}{c}" for c in ParametroSistema.objects.values_list("clave", flat=True)]
        )
        cache.delete(_CLAVE_FESTIVOS)
        return
    cache.delete(f"{_PREFIJO}{clave}")


def obtener_float(clave: str, defecto: float) -> float:
    """Lee un parámetro numérico; usa `defecto` si no existe."""
    valor = _leer(clave)
    if valor is None:
        return defecto
    try:
        return float(valor)
    except (TypeError, ValueError):
        return defecto


def obtener_int(clave: str, defecto: int) -> int:
    """Lee un parámetro entero."""
    valor = _leer(clave)
    if valor is None:
        return defecto
    try:
        return int(valor)
    except (TypeError, ValueError):
        return defecto


def obtener_lista_int(clave: str, defecto: list[int]) -> list[int]:
    """Lee una lista separada por comas (p. ej. UMBRALES_DIAS)."""
    valor = _leer(clave)
    if valor is None:
        return list(defecto)
    try:
        return [int(parte.strip()) for parte in valor.split(",") if parte.strip()]
    except (TypeError, ValueError):
        return list(defecto)


def festivos() -> set:
    """Conjunto de fechas festivas para días hábiles."""
    enviado, valor = cache.get(_CLAVE_FESTIVOS, (False, None))
    if enviado:
        return valor or set()
    from apps.core.models import Festivo

    fechas = set(Festivo.objects.values_list("fecha", flat=True))
    cache.set(_CLAVE_FESTIVOS, (True, fechas), TTL_SEGUNDOS)
    return fechas

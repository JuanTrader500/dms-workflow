import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def entorno_e2e(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    settings.IA_PROVEEDOR = "fake"
    settings.IA_LIMITE_DIARIO = 200
    settings.IA_UMBRAL_CONFIANZA = 0.85
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    cache.clear()
    yield
    cache.clear()

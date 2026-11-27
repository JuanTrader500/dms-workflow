import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def cache_limpia(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    cache.clear()
    yield
    cache.clear()

import pytest


@pytest.fixture(autouse=True)
def almacenamiento_temporal(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    yield

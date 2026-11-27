import pytest


@pytest.fixture(autouse=True)
def almacenamiento_temporal(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    yield

"""Fixtures mínimas compartidas (Fase 0). Los frentes agregan `tests/<app>/conftest.py`."""

import pytest
from rest_framework.test import APIClient

from apps.core.enums import RolUsuario


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def auxiliar(db):
    from tests.factories import UsuarioFactory

    return UsuarioFactory(rol=RolUsuario.AUXILIAR_ADMIN_PERSONAL)


@pytest.fixture
def lider(db):
    from tests.factories import UsuarioFactory

    return UsuarioFactory(rol=RolUsuario.LIDER)


@pytest.fixture
def colaborador_rol(db):
    from tests.factories import UsuarioFactory

    return UsuarioFactory(rol=RolUsuario.COLABORADOR)


@pytest.fixture
def colaborador(db):
    from tests.factories import ColaboradorFactory

    return ColaboradorFactory()


@pytest.fixture
def incapacidad(db):
    from tests.factories import IncapacidadFactory

    return IncapacidadFactory()


@pytest.fixture
def fake_extractor(monkeypatch):
    """Sustituye la IA real por un extractor determinista (RNF-007, T-25)."""
    from apps.ia import gemini_client
    from apps.ia.gemini_client import FakeExtractor

    extractor = FakeExtractor(confianza=0.95)
    monkeypatch.setattr(gemini_client, "obtener_extractor", lambda: extractor)
    return extractor


@pytest.fixture
def api_autenticada(api, auxiliar):
    api.force_authenticate(auxiliar)
    return api

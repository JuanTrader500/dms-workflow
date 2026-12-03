"""RF-001: endpoints que consumen las pantallas del núcleo (Frente F)."""

import pytest

from apps.core.enums import EstadoCaso
from tests.factories import AlertaPlazoFactory, IncapacidadFactory


@pytest.mark.django_db
def test_resumen_cuenta_por_estado_y_alertas(api_autenticada):
    IncapacidadFactory(estado=EstadoCaso.REGISTRADA)
    IncapacidadFactory(estado=EstadoCaso.REGISTRADA)
    caso = IncapacidadFactory(estado=EstadoCaso.EN_REVISION_INCONSISTENCIA)
    AlertaPlazoFactory(incapacidad=caso)
    AlertaPlazoFactory(incapacidad=caso, umbral_dias=120, atendida=True)

    respuesta = api_autenticada.get("/api/v1/incapacidades/resumen/")

    assert respuesta.status_code == 200
    assert respuesta.data["total"] == 3
    assert respuesta.data["por_estado"]["REGISTRADA"] == 2
    assert respuesta.data["en_revision"] == 1
    assert respuesta.data["alertas_abiertas"] == 1


@pytest.mark.django_db
def test_listado_filtra_por_estado(api_autenticada):
    IncapacidadFactory(estado=EstadoCaso.REGISTRADA)
    IncapacidadFactory(estado=EstadoCaso.VALIDADA)

    respuesta = api_autenticada.get("/api/v1/incapacidades/?estado=VALIDADA")

    assert respuesta.status_code == 200
    assert respuesta.data["count"] == 1
    assert respuesta.data["results"][0]["estado"] == EstadoCaso.VALIDADA

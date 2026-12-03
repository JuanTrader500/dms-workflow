"""RF-017 / RNF-008: persistencia y edición de tramos del reconocimiento."""

from decimal import Decimal

import pytest

from apps.cobro.models import ReconocimientoEconomico
from apps.cobro.services.reconocimiento import guardar_reconocimiento
from apps.core.exceptions import DominioError
from tests.factories import IncapacidadFactory, ParametroReconocimientoFactory


@pytest.mark.django_db
def test_persiste_desglose_para_100_dias():
    incapacidad = IncapacidadFactory(dias_incapacidad=100)

    reconocimiento = guardar_reconocimiento(incapacidad, ibc="3000000")

    assert isinstance(reconocimiento, ReconocimientoEconomico)
    assert len(reconocimiento.desglose) == 3
    assert reconocimiento.desglose[0] == {
        "dia_desde": 1,
        "dia_hasta": 2,
        "dias": 2,
        "porcentaje": "100",
        "responsable": "SERTESA",
        "valor": "200000.00",
    }
    assert reconocimiento.desglose[1]["valor"] == "5896000.00"
    assert reconocimiento.desglose[2]["valor"] == "500000.00"
    assert reconocimiento.ibc == Decimal("3000000")
    assert incapacidad.auditoria.filter(accion="RECONOCIMIENTO_ECONOMICO").exists()


@pytest.mark.django_db
def test_cambio_de_parametro_se_refleja_sin_redeploy():
    ParametroReconocimientoFactory(dia_desde=1, dia_hasta=2, porcentaje=Decimal("100"))
    ParametroReconocimientoFactory(dia_desde=3, dia_hasta=90, porcentaje=Decimal("67"))
    ParametroReconocimientoFactory(dia_desde=91, dia_hasta=180, porcentaje=Decimal("50"))
    incapacidad = IncapacidadFactory(dias_incapacidad=100)

    primero = guardar_reconocimiento(incapacidad)
    assert primero.desglose[1]["porcentaje"] == "67"

    from apps.core.models import ParametroReconocimiento

    ParametroReconocimiento.objects.filter(dia_desde=3).update(porcentaje=Decimal("70"))
    segundo = guardar_reconocimiento(incapacidad)

    assert segundo.desglose[1]["porcentaje"] == "70"


@pytest.mark.django_db
def test_mas_de_180_dias_incluye_colaborador():
    incapacidad = IncapacidadFactory(dias_incapacidad=200)
    reconocimiento = guardar_reconocimiento(incapacidad)
    assert reconocimiento.desglose[-1]["responsable"] == "COLABORADOR"


@pytest.mark.django_db
def test_sin_dias_falla():
    incapacidad = IncapacidadFactory(dias_incapacidad=None, fecha_fin=None)
    with pytest.raises(DominioError):
        guardar_reconocimiento(incapacidad)


@pytest.mark.django_db
def test_api_calcula_y_consulta_reconocimiento(api_autenticada):
    incapacidad = IncapacidadFactory(dias_incapacidad=3)

    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{incapacidad.pk}/reconocimiento/",
        {"ibc": "3000000"},
        format="json",
    )
    assert respuesta.status_code == 200, respuesta.data
    assert respuesta.data["desglose"][0]["responsable"] == "SERTESA"

    respuesta = api_autenticada.get(f"/api/v1/incapacidades/{incapacidad.pk}/reconocimiento/")
    assert respuesta.status_code == 200
    assert respuesta.data["ibc"] == "3000000.00"

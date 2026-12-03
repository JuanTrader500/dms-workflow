"""RF-014/015 / RN-014: concepto de rehabilitación y alerta al día 150."""

import datetime as dt

import pytest

from apps.core.enums import EstadoCaso, ResultadoConcepto, TipoAlerta
from apps.incapacidades.models import AlertaPlazo
from apps.incapacidades.services.alertas import generar_alertas_umbral
from apps.incapacidades.services.rehabilitacion import registrar_concepto
from tests.factories import IncapacidadFactory

HOY = dt.date(2026, 11, 16)


@pytest.mark.django_db
def test_concepto_antes_del_dia_150_marca_remision_afp():
    incapacidad = IncapacidadFactory(fecha_inicio=HOY - dt.timedelta(days=99))

    concepto = registrar_concepto(incapacidad, HOY, ResultadoConcepto.FAVORABLE, None)

    assert concepto.fecha_remision_afp is not None
    assert incapacidad.auditoria.filter(accion="CONCEPTO_REHABILITACION").exists()


@pytest.mark.django_db
def test_concepto_despues_del_dia_150_no_marca_remision():
    incapacidad = IncapacidadFactory(fecha_inicio=HOY - dt.timedelta(days=149))

    concepto = registrar_concepto(incapacidad, HOY, ResultadoConcepto.DESFAVORABLE, None)

    assert concepto.fecha_remision_afp is None


@pytest.mark.django_db
def test_alerta_rehabilitacion_al_dia_150_y_se_atiende_con_concepto():
    incapacidad = IncapacidadFactory(
        estado=EstadoCaso.REGISTRADA, fecha_inicio=HOY - dt.timedelta(days=149)
    )

    assert generar_alertas_umbral(HOY) >= 2
    alerta = AlertaPlazo.objects.get(incapacidad=incapacidad, tipo=TipoAlerta.REHABILITACION)
    assert alerta.umbral_dias == 150

    registrar_concepto(incapacidad, HOY, ResultadoConcepto.FAVORABLE, None)
    alerta.refresh_from_db()
    assert alerta.atendida is True


@pytest.mark.django_db
def test_api_concepto_rehabilitacion(api_autenticada):
    incapacidad = IncapacidadFactory(fecha_inicio=HOY - dt.timedelta(days=149))

    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{incapacidad.pk}/concepto-rehabilitacion/",
        {"fecha_emision": HOY.isoformat(), "resultado": "FAVORABLE"},
        format="json",
    )
    assert respuesta.status_code == 200, respuesta.data

    respuesta = api_autenticada.get(
        f"/api/v1/incapacidades/{incapacidad.pk}/concepto-rehabilitacion/"
    )
    assert respuesta.status_code == 200
    assert respuesta.data["resultado"] == "FAVORABLE"

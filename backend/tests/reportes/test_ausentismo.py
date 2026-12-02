"""RF-021 / RN-017: reporte mensual de ausentismo."""

import datetime as dt

import pytest

from apps.core.enums import EstadoCaso
from apps.reportes.models import ReporteAusentismo
from apps.reportes.services.ausentismo import enviar_a_sgsst, generar_reporte
from tests.factories import EntidadFactory, IncapacidadFactory, UsuarioFactory


@pytest.mark.django_db
def test_genera_csv_y_vincula_casos_del_mes():
    entidad = EntidadFactory(nombre="Sanitas")
    caso = IncapacidadFactory(
        entidad=entidad,
        estado=EstadoCaso.PAGADA,
        fecha_inicio=dt.date(2026, 11, 2),
        fecha_fin=dt.date(2026, 11, 4),
    )
    IncapacidadFactory(fecha_inicio=dt.date(2026, 9, 1), fecha_fin=dt.date(2026, 9, 2))

    reporte = generar_reporte("2026-11")

    assert isinstance(reporte, ReporteAusentismo)
    assert reporte.archivo
    assert list(reporte.incapacidades.all()) == [caso]
    contenido = reporte.archivo.read().decode("utf-8")
    assert "identificacion" in contenido
    assert "diagnostico" not in contenido.lower()
    assert str(caso.pk) in contenido


@pytest.mark.django_db
def test_regenerar_reporte_es_idempotente():
    generar_reporte("2026-11")
    generar_reporte("2026-11")
    assert ReporteAusentismo.objects.filter(periodo="2026-11").count() == 1


@pytest.mark.django_db
def test_enviar_a_sgsst_marca_y_notifica():
    lider = UsuarioFactory(rol="LIDER")
    reporte = generar_reporte("2026-11")

    enviar_a_sgsst(reporte)
    enviar_a_sgsst(reporte)

    reporte.refresh_from_db()
    assert reporte.enviado_sgsst is True
    assert lider.notificaciones.count() == 1


@pytest.mark.django_db
def test_api_generar_descargar_y_enviar(api_autenticada):
    IncapacidadFactory(fecha_inicio=dt.date(2026, 11, 2), fecha_fin=dt.date(2026, 11, 4))

    respuesta = api_autenticada.post(
        "/api/v1/reportes-ausentismo/", {"periodo": "2026-11"}, format="json"
    )
    assert respuesta.status_code == 201, respuesta.data
    reporte_id = respuesta.data["id"]

    respuesta = api_autenticada.get(f"/api/v1/reportes-ausentismo/{reporte_id}/contenido/")
    assert respuesta.status_code == 200
    assert respuesta.data["nombre"] == "ausentismo-2026-11.csv"
    assert "caso,colaborador" in respuesta.data["contenido"]

    respuesta = api_autenticada.post(
        f"/api/v1/reportes-ausentismo/{reporte_id}/enviar/", {}, format="json"
    )
    assert respuesta.status_code == 200
    assert respuesta.data["enviado_sgsst"] is True

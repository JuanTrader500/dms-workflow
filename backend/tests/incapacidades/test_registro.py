"""RF-001 / RN-003: registro del caso."""

import datetime as dt

import pytest

from apps.core.enums import EstadoCaso, EstadoItem, TipoCaso
from apps.core.exceptions import ColaboradorNoEncontrado, TipoCasoNoReconocido
from apps.incapacidades.models import Incapacidad
from apps.incapacidades.services.registro import registrar_incapacidad
from tests.factories import ColaboradorFactory, UsuarioFactory

HOY = dt.date(2026, 11, 16)


@pytest.mark.django_db
def test_colaborador_inexistente_no_crea_caso():
    with pytest.raises(ColaboradorNoEncontrado):
        registrar_incapacidad(
            colaborador_id=999,
            tipo_caso=TipoCaso.ENFERMEDAD_GENERAL,
            fecha_inicio=HOY,
            canal="RECEPCION_FISICA",
        )
    assert Incapacidad.objects.count() == 0


@pytest.mark.django_db
def test_colaborador_inactivo_no_crea_caso():
    inactivo = ColaboradorFactory(activo=False)
    with pytest.raises(ColaboradorNoEncontrado):
        registrar_incapacidad(
            colaborador_id=inactivo.pk,
            tipo_caso=TipoCaso.ENFERMEDAD_GENERAL,
            fecha_inicio=HOY,
            canal="RECEPCION_FISICA",
        )


@pytest.mark.django_db
def test_registro_crea_caso_y_checklist():
    from tests.factories import ReglaDocumentalFactory

    ReglaDocumentalFactory(tipo_caso=TipoCaso.ENFERMEDAD_GENERAL)
    colaborador = ColaboradorFactory()
    usuario = UsuarioFactory()

    incapacidad = registrar_incapacidad(
        colaborador_id=colaborador.pk,
        tipo_caso=TipoCaso.ENFERMEDAD_GENERAL,
        fecha_inicio=HOY,
        fecha_remision=HOY,
        canal="RECEPCION_FISICA",
        usuario=usuario,
    )

    assert incapacidad.estado == EstadoCaso.REGISTRADA
    assert incapacidad.remision_tardia is False
    assert incapacidad.checklist.items.count() == 1
    assert incapacidad.checklist.items.first().estado == EstadoItem.PENDIENTE
    assert incapacidad.auditoria.filter(accion="REGISTRO_INCAPACIDAD").exists()


@pytest.mark.django_db
def test_remision_tardia_se_marca_pero_no_bloquea():
    from tests.factories import ReglaDocumentalFactory

    ReglaDocumentalFactory()
    colaborador = ColaboradorFactory()
    incapacidad = registrar_incapacidad(
        colaborador_id=colaborador.pk,
        tipo_caso=TipoCaso.ENFERMEDAD_GENERAL,
        fecha_inicio=HOY - dt.timedelta(days=5),
        fecha_remision=HOY,
        canal="RECEPCION_FISICA",
    )
    assert incapacidad.remision_tardia is True
    assert incapacidad.estado == EstadoCaso.REGISTRADA


@pytest.mark.django_db
def test_tipo_sin_reglas_lanza_y_no_deja_caso():
    colaborador = ColaboradorFactory()
    with pytest.raises(TipoCasoNoReconocido):
        registrar_incapacidad(
            colaborador_id=colaborador.pk,
            tipo_caso=TipoCaso.LICENCIA_MATERNIDAD,
            fecha_inicio=HOY,
            canal="RECEPCION_FISICA",
        )
    assert Incapacidad.objects.count() == 0


@pytest.mark.django_db
def test_api_crear_caso(api_autenticada):
    from tests.factories import ReglaDocumentalFactory

    ReglaDocumentalFactory()
    colaborador = ColaboradorFactory()

    respuesta = api_autenticada.post(
        "/api/v1/incapacidades/",
        {
            "colaborador_id": colaborador.pk,
            "tipo_caso": TipoCaso.ENFERMEDAD_GENERAL,
            "fecha_inicio": HOY.isoformat(),
            "canal": "RECEPCION_FISICA",
        },
        format="json",
    )

    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["estado"] == EstadoCaso.REGISTRADA
    assert respuesta.data["checklist"]["items"][0]["tipo_requerido"] == "CERTIFICADO_INCAPACIDAD"

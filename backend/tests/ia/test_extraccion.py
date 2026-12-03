"""RF-006/007/008 y RNF-007: extracción, consistencia, fallback y resolución."""

import datetime as dt
from unittest import mock

import pytest

from apps.core.enums import EstadoCaso, EstadoValidacion, TipoDocumento
from apps.documentos.services.almacenamiento import guardar_documento
from apps.ia.models import DatosExtraidos
from apps.ia.services.extraccion import evaluar_caso, extraer_datos
from apps.ia.services.resolucion import resolver_discrepancia
from apps.ia.services.uso import estado_ia, registrar_uso
from apps.incapacidades.services.checklist import generar_checklist, validar_completitud
from tests.factories import IncapacidadFactory, ReglaDocumentalFactory, UsuarioFactory
from tests.fixtures.documentos import certificado_pdf

FECHA_INICIO = dt.date(2026, 11, 2)
FECHA_FIN = dt.date(2026, 11, 4)


@pytest.fixture
def caso_listo(db):
    ReglaDocumentalFactory()
    incapacidad = IncapacidadFactory(
        fecha_inicio=FECHA_INICIO,
        fecha_fin=FECHA_FIN,
        dias_incapacidad=3,
    )
    generar_checklist(incapacidad)
    documento = guardar_documento(
        incapacidad, certificado_pdf(), TipoDocumento.CERTIFICADO_INCAPACIDAD, None
    )
    validar_completitud(incapacidad)
    incapacidad.refresh_from_db()
    return incapacidad, documento


def datos_coincidentes(incapacidad):
    colaborador = incapacidad.colaborador
    return {
        "nombre_colaborador": colaborador.nombre,
        "numero_identificacion": colaborador.identificacion,
        "fecha_inicio": FECHA_INICIO,
        "fecha_fin": FECHA_FIN,
        "dias_incapacidad": 3,
        "entidad_emisora": None,
    }


@pytest.mark.django_db
def test_extraccion_coincidente_valida_caso(caso_listo, fake_extractor):
    incapacidad, documento = caso_listo
    fake_extractor.datos = datos_coincidentes(incapacidad)
    fake_extractor.confianza = 0.95

    datos = extraer_datos(documento)

    assert datos.estado == EstadoValidacion.VALIDADO
    assert datos.confianza == 0.95
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.VALIDADA
    assert incapacidad.auditoria.filter(accion="EXTRACCION_IA").exists()


@pytest.mark.django_db
def test_fake_sin_datos_usa_contexto_del_caso(caso_listo, fake_extractor):
    """La demo no debe dejar la extracción vacía: usa los datos registrados como contexto."""
    incapacidad, documento = caso_listo

    datos = extraer_datos(documento)

    assert datos.estado == EstadoValidacion.VALIDADO
    assert datos.nombre_colaborador == incapacidad.colaborador.nombre
    assert datos.numero_identificacion == incapacidad.colaborador.identificacion
    assert datos.fecha_inicio == FECHA_INICIO
    assert datos.fecha_fin == FECHA_FIN
    assert datos.dias_incapacidad == 3


@pytest.mark.django_db
def test_discrepancia_bloquea_el_caso(caso_listo, fake_extractor):
    incapacidad, documento = caso_listo
    fake_extractor.datos = {**datos_coincidentes(incapacidad), "dias_incapacidad": 30}

    datos = extraer_datos(documento)

    assert datos.estado == EstadoValidacion.EN_REVISION
    assert any(d["campo"] == "dias" for d in datos.discrepancias)
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.EN_REVISION_INCONSISTENCIA


@pytest.mark.django_db
def test_confianza_baja_va_a_verificacion_manual(caso_listo, fake_extractor):
    incapacidad, documento = caso_listo
    fake_extractor.datos = datos_coincidentes(incapacidad)
    fake_extractor.confianza = 0.70

    datos = extraer_datos(documento)

    assert datos.estado == EstadoValidacion.VERIFICACION_MANUAL
    incapacidad.refresh_from_db()
    assert incapacidad.estado != EstadoCaso.VALIDADA


@pytest.mark.django_db
def test_documento_clinico_no_llama_a_la_ia(caso_listo, monkeypatch):
    incapacidad, _ = caso_listo
    documento = guardar_documento(incapacidad, certificado_pdf(), TipoDocumento.EPICRISIS, None)
    espia = mock.Mock()
    from apps.ia import gemini_client

    monkeypatch.setattr(gemini_client, "obtener_extractor", espia)

    datos = extraer_datos(documento)

    espia.assert_not_called()
    assert datos.estado == EstadoValidacion.VERIFICACION_MANUAL


@pytest.mark.django_db
def test_ia_no_disponible_no_pierde_datos(caso_listo, fake_extractor):
    _, documento = caso_listo
    fake_extractor.falla = True

    datos = extraer_datos(documento)

    assert datos.estado == EstadoValidacion.VERIFICACION_MANUAL
    assert datos.confianza == 0.0


@pytest.mark.django_db
def test_limite_diario_fuerza_modo_manual(caso_listo, monkeypatch, settings):
    _, documento = caso_listo
    settings.IA_LIMITE_DIARIO = 0
    espia = mock.Mock()
    from apps.ia import gemini_client

    monkeypatch.setattr(gemini_client, "obtener_extractor", espia)

    datos = extraer_datos(documento)

    espia.assert_not_called()
    assert datos.estado == EstadoValidacion.VERIFICACION_MANUAL


@pytest.mark.django_db
def test_evaluar_caso_no_valida_sin_extraccion(caso_listo):
    incapacidad, _ = caso_listo
    assert evaluar_caso(incapacidad) == EstadoCaso.REGISTRADA


@pytest.mark.django_db
def test_resolver_discrepancia_corrige_registro_y_desbloquea(caso_listo, fake_extractor):
    incapacidad, documento = caso_listo
    fake_extractor.datos = {**datos_coincidentes(incapacidad), "dias_incapacidad": 30}
    datos = extraer_datos(documento)
    usuario = UsuarioFactory()

    resolver_discrepancia(datos, "corregir_registro", {"dias_incapacidad": 30}, usuario)

    datos.refresh_from_db()
    incapacidad.refresh_from_db()
    assert datos.estado == EstadoValidacion.CONFIRMADO_MANUAL
    assert datos.confirmado_por == usuario
    assert incapacidad.dias_incapacidad == 30
    assert incapacidad.estado == EstadoCaso.VALIDADA


@pytest.mark.django_db
def test_resolver_accion_invalida(api_autenticada, caso_listo, fake_extractor):
    incapacidad, documento = caso_listo
    fake_extractor.datos = {**datos_coincidentes(incapacidad), "dias_incapacidad": 30}
    datos = extraer_datos(documento)

    respuesta = api_autenticada.post(
        f"/api/v1/datos-extraidos/{datos.pk}/resolver-discrepancia/",
        {"accion": "borrar_todo", "valores": {}},
        format="json",
    )
    assert respuesta.status_code == 400


@pytest.mark.django_db
def test_uso_diario_y_estado(settings):
    assert estado_ia()["disponible"] is True
    assert registrar_uso() == 1
    assert registrar_uso() == 2
    assert estado_ia()["usados_hoy"] == 2


@pytest.mark.django_db
def test_api_estado_ia(api_autenticada):
    respuesta = api_autenticada.get("/api/v1/ia/estado/")
    assert respuesta.status_code == 200
    assert respuesta.data["proveedor"] == "fake"
    assert "usados_hoy" in respuesta.data


@pytest.mark.django_db
def test_api_extraer_documento(api_autenticada, caso_listo, fake_extractor):
    incapacidad, documento = caso_listo
    fake_extractor.datos = datos_coincidentes(incapacidad)

    respuesta = api_autenticada.post(f"/api/v1/documentos/{documento.pk}/extraer/")

    assert respuesta.status_code == 200, respuesta.data
    assert DatosExtraidos.objects.filter(documento=documento).exists()

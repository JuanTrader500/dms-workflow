"""CA-01..CA-08 / T-41: flujo crítico completo por API.

Registro → checklist → carga → extracción IA → consistencia → asociación de entidad
→ reconocimiento → radicación → TRANSCRITA → respuesta de la entidad.
"""

import datetime as dt
from unittest import mock

import pytest

from apps.core.enums import EstadoCaso, EstadoValidacion, TipoDocumento
from apps.incapacidades.models import AlertaPlazo
from apps.scheduler import jobs
from tests.factories import (
    ColaboradorFactory,
    EntidadFactory,
    PlazoTranscripcionFactory,
    ReglaDocumentalFactory,
)
from tests.fixtures.documentos import certificado_pdf

INICIO = dt.date(2026, 11, 2)
FIN = dt.date(2026, 11, 4)


def preparar_catalogo(nombre_entidad="Sanitas", por_correo=True, plazo=1095):
    ReglaDocumentalFactory()
    colaborador = ColaboradorFactory()
    entidad = EntidadFactory(nombre=nombre_entidad, transcripcion_por_correo=por_correo)
    PlazoTranscripcionFactory(entidad=entidad, tipo_caso=None, plazo_dias=plazo)
    return colaborador, entidad


def crear_caso(api, colaborador):
    respuesta = api.post(
        "/api/v1/incapacidades/",
        {
            "colaborador_id": colaborador.pk,
            "tipo_caso": "ENFERMEDAD_GENERAL",
            "fecha_inicio": INICIO.isoformat(),
            "fecha_fin": FIN.isoformat(),
            "canal": "RECEPCION_FISICA",
        },
        format="json",
    )
    assert respuesta.status_code == 201, respuesta.data
    return respuesta.data


def subir_certificado(api, caso_id):
    respuesta = api.post(
        "/api/v1/documentos/",
        {
            "incapacidad": caso_id,
            "tipo_documento": TipoDocumento.CERTIFICADO_INCAPACIDAD,
            "archivo": certificado_pdf(),
        },
        format="multipart",
    )
    assert respuesta.status_code == 201, respuesta.data
    return respuesta.data


def datos_extraidos(api, caso_id):
    respuesta = api.get(f"/api/v1/datos-extraidos/?incapacidad={caso_id}")
    assert respuesta.status_code == 200
    return respuesta.json()["results"]


@pytest.mark.django_db
def test_flujo_critico_completo(api_autenticada, fake_extractor):
    colaborador, entidad = preparar_catalogo()
    caso = crear_caso(api_autenticada, colaborador)
    assert caso["estado"] == EstadoCaso.REGISTRADA

    documento = subir_certificado(api_autenticada, caso["id"])

    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/validar-completitud/", {}, format="json"
    )
    assert respuesta.status_code == 200
    assert respuesta.data["completo"] is True

    fake_extractor.datos = {
        "nombre_colaborador": colaborador.nombre,
        "numero_identificacion": colaborador.identificacion,
        "fecha_inicio": INICIO,
        "fecha_fin": FIN,
        "dias_incapacidad": 3,
        "entidad_emisora": None,
    }
    respuesta = api_autenticada.post(f"/api/v1/documentos/{documento['id']}/extraer/")
    assert respuesta.status_code == 200, respuesta.data
    assert respuesta.data["estado"] == EstadoValidacion.VALIDADO

    respuesta = api_autenticada.get(f"/api/v1/incapacidades/{caso['id']}/")
    assert respuesta.data["estado"] == EstadoCaso.VALIDADA

    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/asociar-entidad/",
        {"entidad": entidad.pk},
        format="json",
    )
    assert respuesta.status_code == 200
    assert (
        respuesta.json()["fecha_limite_transcripcion"]
        == (INICIO + dt.timedelta(days=1095)).isoformat()
    )

    respuesta = api_autenticada.get(f"/api/v1/incapacidades/{caso['id']}/reconocimiento/")
    assert respuesta.status_code == 404
    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/reconocimiento/",
        {"ibc": "3000000"},
        format="json",
    )
    assert respuesta.status_code == 200
    assert len(respuesta.data["desglose"]) == 2
    assert respuesta.data["desglose"][0]["valor"] == "200000.00"

    respuesta = api_autenticada.post(
        "/api/v1/radicaciones/",
        {
            "incapacidad": caso["id"],
            "fecha_radicacion": "2026-11-20",
            "numero_radicado": "R-E2E-1",
            "evidencia": certificado_pdf(),
        },
        format="multipart",
    )
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["por_correo"] is True
    radicacion_id = respuesta.data["id"]

    respuesta = api_autenticada.get(f"/api/v1/incapacidades/{caso['id']}/")
    assert respuesta.data["estado"] == EstadoCaso.TRANSCRITA

    respuesta = api_autenticada.post(
        f"/api/v1/radicaciones/{radicacion_id}/respuesta/",
        {"respuesta": "PAGADA"},
        format="json",
    )
    assert respuesta.status_code == 200, respuesta.data

    respuesta = api_autenticada.get(f"/api/v1/incapacidades/{caso['id']}/")
    assert respuesta.data["estado"] == EstadoCaso.PAGADA

    auditoria = api_autenticada.get(f"/api/v1/auditoria/?incapacidad={caso['id']}").data["results"]
    acciones = {evento["accion"] for evento in auditoria}
    assert {
        "REGISTRO_INCAPACIDAD",
        "CARGAR_DOCUMENTO",
        "EXTRACCION_IA",
        "ASOCIAR_ENTIDAD",
        "RECONOCIMIENTO_ECONOMICO",
        "RADICAR",
        "RESPUESTA_ENTIDAD",
    } <= acciones


@pytest.mark.django_db
def test_discrepancia_bloquea_y_resolucion_humana_desbloquea(api_autenticada, fake_extractor):
    colaborador, entidad = preparar_catalogo()
    caso = crear_caso(api_autenticada, colaborador)
    documento = subir_certificado(api_autenticada, caso["id"])
    api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/validar-completitud/", {}, format="json"
    )

    fake_extractor.datos = {
        "nombre_colaborador": colaborador.nombre,
        "numero_identificacion": colaborador.identificacion,
        "fecha_inicio": INICIO,
        "fecha_fin": FIN,
        "dias_incapacidad": 30,
        "entidad_emisora": None,
    }
    respuesta = api_autenticada.post(f"/api/v1/documentos/{documento['id']}/extraer/")
    assert respuesta.data["estado"] == EstadoValidacion.EN_REVISION

    respuesta = api_autenticada.get(f"/api/v1/incapacidades/{caso['id']}/")
    assert respuesta.data["estado"] == EstadoCaso.EN_REVISION_INCONSISTENCIA

    respuesta = api_autenticada.post(
        "/api/v1/radicaciones/",
        {
            "incapacidad": caso["id"],
            "fecha_radicacion": "2026-11-20",
            "evidencia": certificado_pdf(),
        },
        format="multipart",
    )
    assert respuesta.status_code == 409

    datos = datos_extraidos(api_autenticada, caso["id"])
    assert len(datos) == 1
    respuesta = api_autenticada.post(
        f"/api/v1/datos-extraidos/{datos[0]['id']}/resolver-discrepancia/",
        {"accion": "corregir_registro", "valores": {"dias_incapacidad": 30}},
        format="json",
    )
    assert respuesta.status_code == 200, respuesta.data
    assert respuesta.data["estado"] == EstadoValidacion.CONFIRMADO_MANUAL

    respuesta = api_autenticada.get(f"/api/v1/incapacidades/{caso['id']}/")
    assert respuesta.data["estado"] == EstadoCaso.VALIDADA
    assert respuesta.data["dias_incapacidad"] == 30

    api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/asociar-entidad/",
        {"entidad": entidad.pk},
        format="json",
    )
    respuesta = api_autenticada.post(
        "/api/v1/radicaciones/",
        {
            "incapacidad": caso["id"],
            "fecha_radicacion": "2026-11-20",
            "evidencia": certificado_pdf(),
        },
        format="multipart",
    )
    assert respuesta.status_code == 201, respuesta.data


@pytest.mark.django_db
def test_modo_manual_cuando_se_agota_el_cupo(api_autenticada, settings, monkeypatch):
    colaborador, _ = preparar_catalogo()
    caso = crear_caso(api_autenticada, colaborador)
    documento = subir_certificado(api_autenticada, caso["id"])
    api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/validar-completitud/", {}, format="json"
    )
    settings.IA_LIMITE_DIARIO = 0

    from apps.ia import gemini_client

    espia = mock.Mock()
    monkeypatch.setattr(gemini_client, "obtener_extractor", espia)

    respuesta = api_autenticada.post(f"/api/v1/documentos/{documento['id']}/extraer/")
    assert respuesta.status_code == 200
    assert respuesta.data["estado"] == EstadoValidacion.VERIFICACION_MANUAL
    espia.assert_not_called()

    respuesta = api_autenticada.get("/api/v1/ia/estado/")
    assert respuesta.data["disponible"] is False
    assert respuesta.data["modo_manual"] is True


@pytest.mark.django_db
def test_alerta_de_vencimiento_en_el_flujo(api_autenticada, fake_extractor):
    """CA-08: los casos validados generan alerta cuando se acerca el vencimiento."""
    colaborador, entidad = preparar_catalogo(nombre_entidad="SOS", plazo=3)
    caso = crear_caso(api_autenticada, colaborador)
    documento = subir_certificado(api_autenticada, caso["id"])
    api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/validar-completitud/", {}, format="json"
    )
    fake_extractor.datos = {
        "nombre_colaborador": colaborador.nombre,
        "numero_identificacion": colaborador.identificacion,
        "fecha_inicio": INICIO,
        "fecha_fin": FIN,
        "dias_incapacidad": 3,
    }
    api_autenticada.post(f"/api/v1/documentos/{documento['id']}/extraer/")
    api_autenticada.post(
        f"/api/v1/incapacidades/{caso['id']}/asociar-entidad/",
        {"entidad": entidad.pk},
        format="json",
    )

    jobs.alertas_transcripcion()

    assert AlertaPlazo.objects.filter(incapacidad_id=caso["id"], atendida=False).exists()
    respuesta = api_autenticada.get(f"/api/v1/alertas/?incapacidad={caso['id']}")
    assert respuesta.status_code == 200

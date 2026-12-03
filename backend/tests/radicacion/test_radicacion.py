"""RF-009..011 / RN-006 / RN-007: plazos, radicación y respuesta."""

import datetime as dt

import pytest

from apps.core.enums import EstadoCaso, TipoCaso
from apps.core.exceptions import CasoBloqueado, DominioError, PlazoNoParametrizado
from apps.entidades.services.plazos import (
    asociar_entidad,
    calcular_fecha_limite,
    canal_transcripcion,
)
from apps.radicacion.models import Radicacion
from apps.radicacion.services.radicar import (
    registrar_radicacion,
    registrar_respuesta_entidad,
)
from tests.factories import (
    ChecklistDocumentalFactory,
    EntidadFactory,
    IncapacidadFactory,
    PlazoTranscripcionFactory,
)
from tests.fixtures.documentos import certificado_pdf

INICIO = dt.date(2026, 1, 1)


@pytest.mark.django_db
def test_plazo_entidad_especifica_tiene_prioridad():
    entidad = EntidadFactory()
    PlazoTranscripcionFactory(entidad=entidad, tipo_caso=None, plazo_dias=365)
    PlazoTranscripcionFactory(entidad=entidad, tipo_caso=TipoCaso.ACCIDENTE_TRANSITO, plazo_dias=15)
    incapacidad = IncapacidadFactory(
        tipo_caso=TipoCaso.ACCIDENTE_TRANSITO, entidad=entidad, fecha_inicio=INICIO
    )
    assert calcular_fecha_limite(incapacidad) == INICIO + dt.timedelta(days=15)


@pytest.mark.django_db
def test_plazo_generico_sanitas_1095_dias():
    entidad = EntidadFactory(nombre="Sanitas", transcripcion_por_correo=True)
    PlazoTranscripcionFactory(entidad=entidad, tipo_caso=None, plazo_dias=1095)
    incapacidad = IncapacidadFactory(entidad=entidad, fecha_inicio=INICIO)
    assert calcular_fecha_limite(incapacidad) == INICIO + dt.timedelta(days=1095)


@pytest.mark.django_db
def test_sin_plazo_lanza_no_parametrizado():
    entidad = EntidadFactory()
    incapacidad = IncapacidadFactory(entidad=entidad)
    with pytest.raises(PlazoNoParametrizado):
        calcular_fecha_limite(incapacidad)


@pytest.mark.django_db
def test_asociar_entidad_calcula_y_audita():
    entidad = EntidadFactory()
    PlazoTranscripcionFactory(entidad=entidad, plazo_dias=15)
    incapacidad = IncapacidadFactory(fecha_inicio=INICIO)

    asociar_entidad(incapacidad, entidad, None)

    incapacidad.refresh_from_db()
    assert incapacidad.entidad_id == entidad.pk
    assert incapacidad.fecha_limite_transcripcion == INICIO + dt.timedelta(days=15)
    assert incapacidad.auditoria.filter(accion="ASOCIAR_ENTIDAD").exists()


def test_canal_transcripcion():
    assert canal_transcripcion(EntidadFactory.build(transcripcion_por_correo=True)) == "CORREO"
    assert canal_transcripcion(EntidadFactory.build(transcripcion_por_correo=False)) == "PORTAL"


@pytest.mark.django_db
def test_radicar_bloqueado_si_checklist_incompleto():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.VALIDADA)
    ChecklistDocumentalFactory(incapacidad=incapacidad, completo=False)
    with pytest.raises(CasoBloqueado):
        registrar_radicacion(incapacidad, INICIO, "R-1", certificado_pdf(), None)


@pytest.mark.django_db
def test_radicar_bloqueado_si_no_esta_validada():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.REGISTRADA)
    ChecklistDocumentalFactory(incapacidad=incapacidad, completo=True)
    with pytest.raises(CasoBloqueado):
        registrar_radicacion(incapacidad, INICIO, "R-1", certificado_pdf(), None)


@pytest.mark.django_db
def test_radicar_cambia_a_transcrita_y_marca_correo():
    entidad = EntidadFactory(transcripcion_por_correo=True)
    incapacidad = IncapacidadFactory(estado=EstadoCaso.VALIDADA, entidad=entidad)
    ChecklistDocumentalFactory(incapacidad=incapacidad, completo=True)

    radicacion = registrar_radicacion(incapacidad, INICIO, "R-123", certificado_pdf(), None)

    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.TRANSCRITA
    assert radicacion.por_correo is True
    assert radicacion.numero_radicado == "R-123"
    assert radicacion.evidencia.storage.exists(radicacion.evidencia.name)
    assert incapacidad.auditoria.filter(accion="RADICAR").exists()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "respuesta,esperado",
    [
        ("ACEPTADA", EstadoCaso.COBRADA),
        ("PAGADA", EstadoCaso.PAGADA),
        ("RECHAZADA", EstadoCaso.RECHAZADA),
    ],
)
def test_respuesta_entidad_mapea_estado(respuesta, esperado):
    incapacidad = IncapacidadFactory(estado=EstadoCaso.TRANSCRITA)
    radicacion = Radicacion.objects.create(incapacidad=incapacidad, fecha_radicacion=INICIO)

    registrar_respuesta_entidad(
        radicacion, respuesta, None, causal="Causal" if respuesta == "RECHAZADA" else ""
    )

    incapacidad.refresh_from_db()
    radicacion.refresh_from_db()
    assert incapacidad.estado == esperado
    assert radicacion.respuesta_entidad == respuesta


@pytest.mark.django_db
def test_rechazo_sin_causal_falla():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.TRANSCRITA)
    radicacion = Radicacion.objects.create(incapacidad=incapacidad, fecha_radicacion=INICIO)
    with pytest.raises(DominioError):
        registrar_respuesta_entidad(radicacion, "RECHAZADA", None)


@pytest.mark.django_db
def test_api_descarga_evidencia_de_radicacion(api_autenticada):
    entidad = EntidadFactory()
    incapacidad = IncapacidadFactory(estado=EstadoCaso.VALIDADA, entidad=entidad)
    ChecklistDocumentalFactory(incapacidad=incapacidad, completo=True)
    radicacion = registrar_radicacion(incapacidad, INICIO, "R-EVIDENCIA", certificado_pdf(), None)

    respuesta = api_autenticada.get(f"/api/v1/radicaciones/{radicacion.pk}/evidencia/")

    assert respuesta.status_code == 200
    assert respuesta["Content-Type"] == "application/pdf"
    assert b"".join(respuesta.streaming_content)


@pytest.mark.django_db
def test_api_radicar_y_responder(api_autenticada):
    entidad = EntidadFactory()
    incapacidad = IncapacidadFactory(estado=EstadoCaso.VALIDADA, entidad=entidad)
    ChecklistDocumentalFactory(incapacidad=incapacidad, completo=True)

    respuesta = api_autenticada.post(
        "/api/v1/radicaciones/",
        {
            "incapacidad": incapacidad.pk,
            "fecha_radicacion": INICIO.isoformat(),
            "numero_radicado": "R-9",
            "evidencia": certificado_pdf(),
        },
        format="multipart",
    )
    assert respuesta.status_code == 201, respuesta.data

    respuesta = api_autenticada.post(
        f"/api/v1/radicaciones/{respuesta.data['id']}/respuesta/",
        {"respuesta": "PAGADA"},
        format="json",
    )
    assert respuesta.status_code == 200, respuesta.data
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.PAGADA

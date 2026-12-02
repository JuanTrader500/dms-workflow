"""RF-016 / RF-018 / RF-019 / RF-020: seguimiento, persuasivo y escalamiento."""

import datetime as dt

import pytest
from django.utils import timezone

from apps.cobro.models import EscalamientoCartera, GestionJuridica, RequerimientoCobro
from apps.cobro.services.escalamiento import (
    escalar_a_cartera,
    escalar_a_juridica,
    registrar_decision_final,
)
from apps.cobro.services.persuasivo import registrar_requerimiento
from apps.cobro.services.seguimiento import registrar_seguimiento
from apps.core.enums import DecisionFinal, EstadoCaso
from apps.core.exceptions import DominioError
from tests.factories import IncapacidadFactory

HOY = dt.date(2026, 11, 16)


@pytest.mark.django_db
def test_seguimiento_en_gestion_fija_fecha_inicio_cobro():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.COBRADA)

    seguimiento = registrar_seguimiento(incapacidad, "EN_GESTION", "1500000", None, None)

    incapacidad.refresh_from_db()
    assert seguimiento.estado == "EN_GESTION"
    assert seguimiento.saldo_adeudado == 1500000
    assert incapacidad.fecha_inicio_cobro == timezone.localdate()
    assert incapacidad.auditoria.filter(accion="SEGUIMIENTO_COBRO").exists()


@pytest.mark.django_db
def test_pago_en_seguimiento_cierra_el_caso():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.COBRADA)

    registrar_seguimiento(incapacidad, "PAGADO", "0", None, None)

    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.PAGADA


@pytest.mark.django_db
def test_pago_desde_transcrita_pasa_por_cobrada():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.TRANSCRITA)

    registrar_seguimiento(incapacidad, "PAGADO", "0", None, None)

    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.PAGADA


@pytest.mark.django_db
def test_estado_de_cobro_invalido_falla():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.COBRADA)
    with pytest.raises(DominioError):
        registrar_seguimiento(incapacidad, "PERDIDO", "0", None, None)


@pytest.mark.django_db
def test_plazo_maximo_de_cobro_audita():
    incapacidad = IncapacidadFactory(
        estado=EstadoCaso.COBRADA,
        fecha_inicio_cobro=timezone.localdate() - dt.timedelta(days=1100),
    )

    registrar_seguimiento(incapacidad, "EN_GESTION", "1000", None, None)

    assert incapacidad.auditoria.filter(accion="PLAZO_MAXIMO_COBRO_VENCIDO").exists()


@pytest.mark.django_db
def test_api_seguimiento_cobro(api_autenticada):
    incapacidad = IncapacidadFactory(estado=EstadoCaso.COBRADA)

    respuesta = api_autenticada.post(
        "/api/v1/seguimientos-cobro/",
        {"incapacidad": incapacidad.pk, "estado": "EN_GESTION", "saldo": "250000"},
        format="json",
    )
    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data["estado"] == "EN_GESTION"

    respuesta = api_autenticada.get(f"/api/v1/seguimientos-cobro/?incapacidad={incapacidad.pk}")
    assert respuesta.data["count"] == 1


@pytest.mark.django_db
def test_dos_requerimientos_maximo_y_fecha_inicio_cobro():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.TRANSCRITA)

    primero = registrar_requerimiento(incapacidad, "Hecho 1", "Derecho 1", None)
    segundo = registrar_requerimiento(incapacidad, "Hecho 2", "Derecho 2", None)

    incapacidad.refresh_from_db()
    assert (primero.numero, segundo.numero) == (1, 2)
    assert incapacidad.fecha_inicio_cobro == timezone.localdate()
    with pytest.raises(DominioError):
        registrar_requerimiento(incapacidad, "Hecho 3", "Derecho 3", None)
    assert RequerimientoCobro.objects.filter(incapacidad=incapacidad).count() == 2


@pytest.mark.django_db
def test_escalamiento_a_cartera_es_idempotente():
    incapacidad = IncapacidadFactory(
        estado=EstadoCaso.COBRADA,
        fecha_inicio_cobro=HOY - dt.timedelta(days=200),
    )

    assert escalar_a_cartera(HOY) == 1
    assert escalar_a_cartera(HOY) == 0
    escalamiento = EscalamientoCartera.objects.get(incapacidad=incapacidad)
    assert escalamiento.fecha_traslado == HOY


@pytest.mark.django_db
def test_escalamiento_a_juridica_y_decision_final():
    incapacidad = IncapacidadFactory(
        estado=EstadoCaso.COBRADA,
        fecha_inicio_cobro=HOY - dt.timedelta(days=200),
    )
    escalar_a_cartera(HOY)
    escalamiento = EscalamientoCartera.objects.get(incapacidad=incapacidad)

    with pytest.raises(DominioError):
        escalar_a_juridica(escalamiento, None)

    escalamiento.gestion_agotada = True
    escalamiento.save(update_fields=["gestion_agotada", "actualizado_en"])
    escalar_a_juridica(escalamiento, None)
    gestion = GestionJuridica.objects.get(escalamiento=escalamiento)

    registrar_decision_final(gestion, DecisionFinal.RECUPERAR, None)

    gestion.refresh_from_db()
    escalamiento.refresh_from_db()
    assert gestion.decision_final == DecisionFinal.RECUPERAR
    assert escalamiento.pago_recuperado is True

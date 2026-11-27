"""RF-013 / RF-014 / RF-005: jobs idempotentes y avisos de subsanación."""

import datetime as dt

import pytest

from apps.core.enums import EstadoCaso, TipoAlerta
from apps.incapacidades.models import AlertaPlazo, AvisoSubsanacion
from apps.incapacidades.services.alertas import (
    generar_alertas_transcripcion,
    generar_alertas_umbral,
)
from apps.incapacidades.services.subsanacion import emitir_aviso, procesar_plazos_vencidos
from apps.scheduler import jobs
from tests.factories import IncapacidadFactory, UsuarioFactory

HOY = dt.date(2026, 11, 16)


@pytest.mark.django_db
def test_alerta_transcripcion_en_ventana_es_idempotente():
    caso = IncapacidadFactory(
        estado=EstadoCaso.VALIDADA, fecha_limite_transcripcion=HOY + dt.timedelta(days=3)
    )

    assert generar_alertas_transcripcion(HOY) == 1
    assert generar_alertas_transcripcion(HOY) == 0

    alerta = AlertaPlazo.objects.get(incapacidad=caso)
    assert alerta.tipo == TipoAlerta.VENCIMIENTO_TRANSCRIPCION
    assert caso.auditoria.filter(accion="ALERTA_TRANSCRIPCION").exists()


@pytest.mark.django_db
def test_alerta_transcripcion_ignora_fuera_de_ventana_y_transcritos():
    IncapacidadFactory(
        estado=EstadoCaso.VALIDADA, fecha_limite_transcripcion=HOY + dt.timedelta(days=30)
    )
    IncapacidadFactory(
        estado=EstadoCaso.TRANSCRITA, fecha_limite_transcripcion=HOY + dt.timedelta(days=1)
    )
    assert generar_alertas_transcripcion(HOY) == 0


@pytest.mark.django_db
def test_alerta_umbral_en_dia_exacto_es_idempotente():
    caso = IncapacidadFactory(
        estado=EstadoCaso.REGISTRADA, fecha_inicio=HOY - dt.timedelta(days=89)
    )

    assert generar_alertas_umbral(HOY) == 1
    assert generar_alertas_umbral(HOY) == 0

    alerta = AlertaPlazo.objects.get(incapacidad=caso)
    assert alerta.umbral_dias == 90
    assert alerta.tipo == TipoAlerta.UMBRAL_DIAS


@pytest.mark.django_db
def test_job_de_alertas_usa_el_servicio(monkeypatch):
    llamadas = {}

    def falso(hoy):
        llamadas["hoy"] = hoy
        return 7

    monkeypatch.setattr("apps.incapacidades.services.alertas.generar_alertas_transcripcion", falso)
    jobs.alertas_transcripcion()
    assert "hoy" in llamadas


@pytest.mark.django_db
def test_emitir_aviso_calcula_3_dias_habiles_y_notifica():
    usuario = UsuarioFactory()
    caso = IncapacidadFactory(estado=EstadoCaso.DOC_INCOMPLETA)

    emitir_aviso(caso, 1)
    emitir_aviso(caso, 1)

    aviso = AvisoSubsanacion.objects.get(incapacidad=caso, numero=1)
    from apps.core.services import parametros
    from apps.core.utils.dias_habiles import sumar_dias_habiles

    esperado = sumar_dias_habiles(aviso.fecha_envio, 3, parametros.festivos())
    assert aviso.fecha_limite == esperado
    assert usuario.notificaciones.count() == 1
    assert caso.auditoria.filter(accion="EMITIR_AVISO_SUBSANACION").exists()


@pytest.mark.django_db
def test_plazos_vencidos_emiten_aviso_2_y_pasan_a_decision():
    caso = IncapacidadFactory(estado=EstadoCaso.DOC_INCOMPLETA)
    emitir_aviso(caso, 1)
    aviso1 = AvisoSubsanacion.objects.get(incapacidad=caso, numero=1)
    aviso1.fecha_limite = HOY - dt.timedelta(days=1)
    aviso1.save(update_fields=["fecha_limite"])

    assert procesar_plazos_vencidos(HOY) == 1
    aviso2 = AvisoSubsanacion.objects.get(incapacidad=caso, numero=2)
    assert procesar_plazos_vencidos(HOY) == 0

    aviso2.fecha_limite = HOY - dt.timedelta(days=1)
    aviso2.save(update_fields=["fecha_limite"])
    assert procesar_plazos_vencidos(HOY) == 1

    caso.refresh_from_db()
    assert caso.estado == EstadoCaso.PENDIENTE_DECISION_ADMIN

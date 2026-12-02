"""RF-005 / RN-005: aviso automático y vencimiento de subsanación."""

import datetime as dt

import pytest

from apps.core.enums import EstadoCaso
from apps.incapacidades.models import AvisoSubsanacion
from apps.incapacidades.services.checklist import validar_completitud
from apps.incapacidades.services.subsanacion import emitir_aviso, procesar_plazos_vencidos
from tests.factories import IncapacidadFactory, ReglaDocumentalFactory


@pytest.mark.django_db
def test_validar_incompleto_emite_aviso_1_automatico():
    ReglaDocumentalFactory()
    incapacidad = IncapacidadFactory(estado=EstadoCaso.REGISTRADA)

    faltantes = validar_completitud(incapacidad)

    assert faltantes
    aviso = AvisoSubsanacion.objects.get(incapacidad=incapacidad, numero=1)
    assert aviso.fecha_limite > aviso.fecha_envio


@pytest.mark.django_db
def test_validar_incompleto_no_duplica_aviso_1():
    ReglaDocumentalFactory()
    incapacidad = IncapacidadFactory()

    validar_completitud(incapacidad)
    validar_completitud(incapacidad)

    assert AvisoSubsanacion.objects.filter(incapacidad=incapacidad, numero=1).count() == 1


@pytest.mark.django_db
def test_aviso_vencido_genera_aviso_2_y_decision_administrativa():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.DOC_INCOMPLETA)
    emitir_aviso(incapacidad, 1)
    aviso1 = AvisoSubsanacion.objects.get(incapacidad=incapacidad, numero=1)
    aviso1.fecha_limite = dt.date(2026, 1, 1)
    aviso1.save(update_fields=["fecha_limite"])

    assert procesar_plazos_vencidos(dt.date(2026, 1, 2)) == 1
    aviso2 = AvisoSubsanacion.objects.get(incapacidad=incapacidad, numero=2)
    aviso2.fecha_limite = dt.date(2026, 1, 1)
    aviso2.save(update_fields=["fecha_limite"])

    assert procesar_plazos_vencidos(dt.date(2026, 1, 2)) == 1
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.PENDIENTE_DECISION_ADMIN

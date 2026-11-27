"""RF-002 / RF-004 / RN-004: checklist y completitud."""

import pytest

from apps.core.enums import EstadoCaso, EstadoItem, TipoCaso, TipoDocumento
from apps.incapacidades.services.checklist import validar_completitud, vincular_documento
from tests.factories import (
    DocumentoSoporteFactory,
    IncapacidadFactory,
    ReglaDocumentalFactory,
)


@pytest.fixture
def caso_con_reglas(db):
    ReglaDocumentalFactory(
        tipo_caso=TipoCaso.ACCIDENTE_TRANSITO, tipo_documento=TipoDocumento.CERTIFICADO_INCAPACIDAD
    )
    ReglaDocumentalFactory(
        tipo_caso=TipoCaso.ACCIDENTE_TRANSITO, tipo_documento=TipoDocumento.FURIPS
    )
    from apps.incapacidades.services.checklist import generar_checklist

    incapacidad = IncapacidadFactory(tipo_caso=TipoCaso.ACCIDENTE_TRANSITO)
    generar_checklist(incapacidad)
    return incapacidad


@pytest.mark.django_db
def test_checklist_incompleto_pasa_a_doc_incompleta(caso_con_reglas):
    faltantes = validar_completitud(caso_con_reglas)
    caso_con_reglas.refresh_from_db()
    assert len(faltantes) == 2
    assert caso_con_reglas.estado == EstadoCaso.DOC_INCOMPLETA
    assert caso_con_reglas.checklist.completo is False


@pytest.mark.django_db
def test_vincular_documento_completa_checklist(caso_con_reglas):
    validar_completitud(caso_con_reglas)
    caso_con_reglas.refresh_from_db()
    assert caso_con_reglas.estado == EstadoCaso.DOC_INCOMPLETA

    for tipo in (TipoDocumento.CERTIFICADO_INCAPACIDAD, TipoDocumento.FURIPS):
        documento = DocumentoSoporteFactory(incapacidad=caso_con_reglas, tipo_documento=tipo)
        vincular_documento(caso_con_reglas, documento)

    faltantes = validar_completitud(caso_con_reglas)
    caso_con_reglas.refresh_from_db()

    assert faltantes == []
    assert caso_con_reglas.checklist.completo is True
    assert caso_con_reglas.estado == EstadoCaso.REGISTRADA
    assert all(i.estado == EstadoItem.CARGADO for i in caso_con_reglas.checklist.items.all())


@pytest.mark.django_db
def test_validar_completitud_es_idempotente(caso_con_reglas):
    validar_completitud(caso_con_reglas)
    validar_completitud(caso_con_reglas)
    caso_con_reglas.refresh_from_db()
    assert caso_con_reglas.checklist.items.count() == 2
    assert caso_con_reglas.estado == EstadoCaso.DOC_INCOMPLETA

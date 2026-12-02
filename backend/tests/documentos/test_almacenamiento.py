"""RF-003 / RF-006 / RN-016: validación, hash, etiquetado y destrucción."""

import pytest

from apps.core.enums import EstadoItem, EstadoValidacion, TipoDocumento
from apps.core.exceptions import DocumentoInvalido
from apps.documentos.models import DocumentoSoporte
from apps.documentos.services.almacenamiento import (
    destruir_documentos_clinicos,
    etiquetar_tipo,
    guardar_documento,
    validar_archivo,
)
from apps.incapacidades.models import ItemChecklist
from tests.factories import IncapacidadFactory, ReglaDocumentalFactory, UsuarioFactory
from tests.fixtures.documentos import (
    certificado_jpg,
    certificado_pdf,
    certificado_png,
    docx_falso,
    ejecutable_falso,
)


@pytest.mark.parametrize(
    "fabrica,mime",
    [
        (certificado_pdf, "application/pdf"),
        (certificado_png, "image/png"),
        (certificado_jpg, "image/jpeg"),
    ],
)
def test_acepta_pdf_jpg_png(fabrica, mime):
    assert validar_archivo(fabrica()) == mime


@pytest.mark.parametrize("fabrica", [ejecutable_falso, docx_falso])
def test_rechaza_exe_y_docx(fabrica):
    with pytest.raises(DocumentoInvalido):
        validar_archivo(fabrica())


@pytest.mark.django_db
def test_guardar_calcula_hash_y_vincula_checklist(settings):
    ReglaDocumentalFactory()
    incapacidad = IncapacidadFactory()
    from apps.incapacidades.services.checklist import generar_checklist

    generar_checklist(incapacidad)
    usuario = UsuarioFactory()

    documento = guardar_documento(
        incapacidad, certificado_pdf(), TipoDocumento.CERTIFICADO_INCAPACIDAD, usuario
    )

    assert len(documento.hash_sha256) == 64
    assert documento.formato == "application/pdf"
    assert documento.archivo.storage.exists(documento.archivo.name)
    item = ItemChecklist.objects.get(checklist=incapacidad.checklist)
    assert item.estado == EstadoItem.CARGADO
    assert item.documento_id == documento.pk
    assert incapacidad.auditoria.filter(accion="CARGAR_DOCUMENTO").exists()


@pytest.mark.django_db
def test_documento_clinico_se_marca_y_no_se_extrae():
    incapacidad = IncapacidadFactory()
    documento = guardar_documento(incapacidad, certificado_pdf(), TipoDocumento.EPICRISIS, None)
    assert documento.es_clinico is True


@pytest.mark.django_db
def test_etiquetar_tipo_actualiza_es_clinico():
    incapacidad = IncapacidadFactory()
    documento = guardar_documento(
        incapacidad, certificado_pdf(), TipoDocumento.CERTIFICADO_INCAPACIDAD, None
    )

    etiquetar_tipo(documento, TipoDocumento.HISTORIA_CLINICA, None)

    documento.refresh_from_db()
    assert documento.tipo_documento == TipoDocumento.HISTORIA_CLINICA
    assert documento.es_clinico is True


@pytest.mark.django_db
def test_etiquetar_como_clinico_invalida_extraccion_previa():
    """RN-016: un documento clínico no puede conservar datos extraídos por IA."""
    from apps.ia.models import DatosExtraidos

    incapacidad = IncapacidadFactory()
    documento = guardar_documento(
        incapacidad, certificado_pdf(), TipoDocumento.CERTIFICADO_INCAPACIDAD, None
    )
    DatosExtraidos.objects.create(
        documento=documento,
        estado=EstadoValidacion.VALIDADO,
        confianza=0.95,
        dias_incapacidad=3,
    )

    etiquetar_tipo(documento, TipoDocumento.EPICRISIS, None)

    assert not DatosExtraidos.objects.filter(documento=documento).exists()
    documento.refresh_from_db()
    assert documento.es_clinico is True


@pytest.mark.django_db
def test_destruir_documentos_clinicos_borra_archivo():
    incapacidad = IncapacidadFactory()
    documento = guardar_documento(incapacidad, certificado_pdf(), TipoDocumento.EPICRISIS, None)
    ruta = documento.archivo.name
    almacenamiento = documento.archivo.storage

    assert destruir_documentos_clinicos(incapacidad, None) == 1

    documento.refresh_from_db()
    assert documento.destruido is True
    assert almacenamiento.exists(ruta) is False
    assert incapacidad.auditoria.filter(accion="DESTRUIR_DOCUMENTOS_CLINICOS").exists()


@pytest.mark.django_db
def test_api_subir_documento(api_autenticada):
    incapacidad = IncapacidadFactory()
    respuesta = api_autenticada.post(
        "/api/v1/documentos/",
        {
            "incapacidad": incapacidad.pk,
            "tipo_documento": TipoDocumento.CERTIFICADO_INCAPACIDAD,
            "archivo": certificado_pdf(),
        },
        format="multipart",
    )
    assert respuesta.status_code == 201, respuesta.data
    assert DocumentoSoporte.objects.filter(incapacidad=incapacidad).exists()

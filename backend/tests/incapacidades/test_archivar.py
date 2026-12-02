"""RF-023: archivo del caso y destrucción de documentos clínicos."""

import pytest

from apps.core.enums import EstadoCaso, TipoDocumento
from apps.documentos.services.almacenamiento import guardar_documento
from tests.factories import IncapacidadFactory
from tests.fixtures.documentos import certificado_pdf


@pytest.mark.django_db
def test_archivar_caso_pagada_destruye_documentos_clinicos(api_autenticada, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    incapacidad = IncapacidadFactory(estado=EstadoCaso.PAGADA)
    documento = guardar_documento(incapacidad, certificado_pdf(), TipoDocumento.EPICRISIS, None)
    ruta = documento.archivo.name
    almacenamiento = documento.archivo.storage

    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{incapacidad.pk}/archivar/", {}, format="json"
    )

    assert respuesta.status_code == 200, respuesta.data
    assert respuesta.data["documentos_destruidos"] == 1
    incapacidad.refresh_from_db()
    documento.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.ARCHIVADA
    assert documento.destruido is True
    assert almacenamiento.exists(ruta) is False


@pytest.mark.django_db
def test_no_se_archiva_un_caso_no_pagado(api_autenticada):
    incapacidad = IncapacidadFactory(estado=EstadoCaso.VALIDADA)
    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{incapacidad.pk}/archivar/", {}, format="json"
    )
    assert respuesta.status_code == 409

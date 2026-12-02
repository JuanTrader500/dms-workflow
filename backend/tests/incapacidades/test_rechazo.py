"""RF-012 / RN-009: rechazo y resubsanación."""

import pytest

from apps.core.enums import EstadoCaso
from apps.core.exceptions import DominioError
from apps.incapacidades.services.rechazo import registrar_rechazo, resubsanar
from tests.factories import (
    ChecklistDocumentalFactory,
    IncapacidadFactory,
    ReglaDocumentalFactory,
)


@pytest.mark.django_db
def test_rechazo_requiere_causal_y_cambia_estado():
    incapacidad = IncapacidadFactory(estado=EstadoCaso.TRANSCRITA)

    with pytest.raises(DominioError):
        registrar_rechazo(incapacidad, "", None)

    registrar_rechazo(incapacidad, "Documento no legible", None)
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.RECHAZADA
    assert incapacidad.auditoria.filter(accion="RECHAZO").exists()


@pytest.mark.django_db
def test_resubsanar_incompleto_vuelve_a_doc_incompleta():
    ReglaDocumentalFactory()
    incapacidad = IncapacidadFactory(estado=EstadoCaso.RECHAZADA)

    resubsanar(incapacidad, None)

    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.DOC_INCOMPLETA
    assert incapacidad.auditoria.filter(accion="RESUBSANAR").exists()


@pytest.mark.django_db
def test_resubsanar_completo_y_validado_vuelve_a_validada():
    from apps.core.enums import EstadoValidacion, TipoDocumento
    from apps.incapacidades.services.checklist import generar_checklist
    from tests.factories import DatosExtraidosFactory, DocumentoSoporteFactory

    ReglaDocumentalFactory()
    incapacidad = IncapacidadFactory(estado=EstadoCaso.RECHAZADA)
    generar_checklist(incapacidad)
    documento = DocumentoSoporteFactory(
        incapacidad=incapacidad, tipo_documento=TipoDocumento.CERTIFICADO_INCAPACIDAD
    )
    DatosExtraidosFactory(documento=documento, estado=EstadoValidacion.VALIDADO)
    from apps.incapacidades.services.checklist import vincular_documento

    vincular_documento(incapacidad, documento)
    incapacidad.checklist.completo = True
    incapacidad.checklist.save(update_fields=["completo", "actualizado_en"])

    resubsanar(incapacidad, None)

    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.VALIDADA


@pytest.mark.django_db
def test_api_rechazar_y_resubsanar(api_autenticada):
    ReglaDocumentalFactory()
    incapacidad = IncapacidadFactory(estado=EstadoCaso.TRANSCRITA)
    ChecklistDocumentalFactory(incapacidad=incapacidad, completo=False)

    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{incapacidad.pk}/rechazar/",
        {"causal": "Falta soporte"},
        format="json",
    )
    assert respuesta.status_code == 200
    assert respuesta.data["estado"] == EstadoCaso.RECHAZADA

    respuesta = api_autenticada.post(
        f"/api/v1/incapacidades/{incapacidad.pk}/resubsanar/", {}, format="json"
    )
    assert respuesta.status_code == 200
    assert respuesta.data["estado"] == EstadoCaso.DOC_INCOMPLETA

"""Prueba de contrato entre apps: flujo de servicios A→B→C→D→E.

No sustituye al e2e de Fase 2 (T-41); verifica que los contratos congelados en
Fase 0 encajan entre sí con la IA en modo `FakeExtractor`.
"""

import datetime as dt

import pytest
from django.core.cache import cache

from apps.cobro.services.reconocimiento import guardar_reconocimiento
from apps.core.enums import EstadoCaso, EstadoValidacion, TipoDocumento
from apps.documentos.services.almacenamiento import guardar_documento
from apps.entidades.services.plazos import asociar_entidad
from apps.ia.services.extraccion import extraer_datos
from apps.incapacidades.services.checklist import validar_completitud
from apps.incapacidades.services.registro import registrar_incapacidad
from apps.radicacion.services.radicar import registrar_radicacion, registrar_respuesta_entidad
from tests.factories import (
    ColaboradorFactory,
    EntidadFactory,
    PlazoTranscripcionFactory,
    ReglaDocumentalFactory,
)
from tests.fixtures.documentos import certificado_pdf

INICIO = dt.date(2026, 11, 2)
FIN = dt.date(2026, 11, 4)


@pytest.mark.django_db
def test_flujo_completo_por_servicios(settings, tmp_path, fake_extractor):
    settings.MEDIA_ROOT = tmp_path
    cache.clear()
    ReglaDocumentalFactory()
    colaborador = ColaboradorFactory()
    entidad = EntidadFactory(nombre="Sanitas", transcripcion_por_correo=True)
    PlazoTranscripcionFactory(entidad=entidad, tipo_caso=None, plazo_dias=1095)

    # A: registro + checklist
    incapacidad = registrar_incapacidad(
        colaborador_id=colaborador.pk,
        tipo_caso="ENFERMEDAD_GENERAL",
        fecha_inicio=INICIO,
        fecha_fin=FIN,
        canal="RECEPCION_FISICA",
    )
    assert incapacidad.estado == EstadoCaso.REGISTRADA

    # B: carga de documento
    documento = guardar_documento(
        incapacidad, certificado_pdf(), TipoDocumento.CERTIFICADO_INCAPACIDAD, None
    )
    assert validar_completitud(incapacidad) == []

    # C: extracción con fake y validación
    fake_extractor.datos = {
        "nombre_colaborador": colaborador.nombre,
        "numero_identificacion": colaborador.identificacion,
        "fecha_inicio": INICIO,
        "fecha_fin": FIN,
        "dias_incapacidad": 3,
        "entidad_emisora": None,
    }
    datos = extraer_datos(documento)
    assert datos.estado == EstadoValidacion.VALIDADO
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.VALIDADA

    # D: entidad + radicación
    asociar_entidad(incapacidad, entidad, None)
    incapacidad.refresh_from_db()
    assert incapacidad.fecha_limite_transcripcion == INICIO + dt.timedelta(days=1095)
    radicacion = registrar_radicacion(incapacidad, INICIO, "R-1", certificado_pdf(), None)
    assert radicacion.por_correo is True
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.TRANSCRITA

    # E: reconocimiento
    reconocimiento = guardar_reconocimiento(incapacidad, ibc="3000000")
    assert len(reconocimiento.desglose) == 2
    assert reconocimiento.desglose[0]["responsable"] == "SERTESA"

    # D: respuesta de la entidad
    registrar_respuesta_entidad(radicacion, "PAGADA", None)
    incapacidad.refresh_from_db()
    assert incapacidad.estado == EstadoCaso.PAGADA
    assert incapacidad.auditoria.count() >= 5

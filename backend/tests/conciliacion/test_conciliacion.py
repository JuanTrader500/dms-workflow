"""RF-022 / RN-012: cruce de consignaciones con casos PAGADA."""

import datetime as dt

import pytest

from apps.conciliacion.models import ConciliacionContable
from apps.conciliacion.services.conciliar import cruzar_pagos
from apps.core.enums import EstadoCaso
from apps.core.exceptions import DominioError
from apps.notificaciones.models import Notificacion
from tests.factories import (
    ColaboradorFactory,
    EntidadFactory,
    IncapacidadFactory,
    UsuarioFactory,
)


@pytest.mark.django_db
def test_consignacion_identificada_vincula_caso():
    colaborador = ColaboradorFactory(identificacion="1000000001")
    entidad = EntidadFactory()
    caso = IncapacidadFactory(
        colaborador=colaborador,
        entidad=entidad,
        estado=EstadoCaso.PAGADA,
        fecha_inicio=dt.date(2026, 11, 2),
        fecha_fin=dt.date(2026, 11, 4),
    )

    conciliaciones = cruzar_pagos(
        "2026-11",
        [{"valor": "300000", "identificacion": "1000000001", "entidad": entidad.pk}],
        None,
    )

    conciliacion = conciliaciones[0]
    assert conciliacion.identificado is True
    assert conciliacion.pendiente_identificar is False
    assert list(conciliacion.incapacidades.all()) == [caso]
    assert ConciliacionContable.objects.count() == 1


@pytest.mark.django_db
def test_consignacion_no_identificada_notifica_contabilidad():
    contador = UsuarioFactory(rol="CONTABILIDAD")

    conciliaciones = cruzar_pagos(
        "2026-11", [{"valor": "999999", "identificacion": "000000"}], None
    )

    assert conciliaciones[0].pendiente_identificar is True
    assert Notificacion.objects.filter(destinatario=contador).exists()


@pytest.mark.django_db
def test_periodo_invalido_falla():
    with pytest.raises(DominioError):
        cruzar_pagos("2026-13", [{"valor": "1"}], None)


@pytest.mark.django_db
def test_api_conciliacion(api_autenticada):
    colaborador = ColaboradorFactory(identificacion="1000000002")
    caso = IncapacidadFactory(
        colaborador=colaborador,
        estado=EstadoCaso.PAGADA,
        fecha_inicio=dt.date(2026, 11, 2),
        fecha_fin=dt.date(2026, 11, 4),
    )

    respuesta = api_autenticada.post(
        "/api/v1/conciliaciones/",
        {
            "periodo": "2026-11",
            "valores": [{"valor": "150000", "identificacion": "1000000002"}],
        },
        format="json",
    )

    assert respuesta.status_code == 201, respuesta.data
    assert respuesta.data[0]["identificado"] is True
    assert caso.pk in respuesta.data[0]["incapacidades"]

    respuesta = api_autenticada.get("/api/v1/conciliaciones/?periodo=2026-11")
    assert respuesta.data["count"] == 1

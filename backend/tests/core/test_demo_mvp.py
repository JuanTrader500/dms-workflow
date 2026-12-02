"""El comando de datos demo debe ser idempotente y dejar los cuatro casos."""

import pytest
from django.core.management import call_command

from apps.conciliacion.models import ConciliacionContable
from apps.core.enums import EstadoCaso
from apps.incapacidades.models import Incapacidad
from apps.radicacion.models import Radicacion
from apps.reportes.models import ReporteAusentismo


@pytest.mark.django_db
def test_cargar_demo_mvp(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    settings.SEED_DEMO = False

    call_command("cargar_demo_mvp", verbosity=0)

    casos = Incapacidad.objects.filter(colaborador__identificacion__startswith="2000")
    assert casos.count() == 5
    assert set(casos.values_list("estado", flat=True)) >= {
        EstadoCaso.PAGADA,
        EstadoCaso.COBRADA,
        EstadoCaso.VALIDADA,
        EstadoCaso.EN_REVISION_INCONSISTENCIA,
    }
    assert ConciliacionContable.objects.filter(identificado=True).exists()
    assert ReporteAusentismo.objects.exists()
    assert all(radicacion.evidencia for radicacion in Radicacion.objects.all())

    call_command("cargar_demo_mvp", verbosity=0, force=True)
    assert Incapacidad.objects.filter(colaborador__identificacion__startswith="2000").count() == 5
    assert all(radicacion.evidencia for radicacion in Radicacion.objects.all())

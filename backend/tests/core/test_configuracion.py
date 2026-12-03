"""RNF-008: configuración editable y efecto sin redeploy."""

from decimal import Decimal

import pytest

from apps.core.models import ParametroReconocimiento, ParametroSistema
from apps.core.services import parametros
from tests.factories import ParametroReconocimientoFactory


@pytest.mark.django_db
def test_patch_parametro_invalida_cache_y_audita(api_autenticada):
    parametro = ParametroSistema.objects.create(
        clave="DIAS_REMISION_MAX", valor="2", descripcion="RN-003"
    )
    assert parametros.obtener_int("DIAS_REMISION_MAX", 0) == 2

    respuesta = api_autenticada.patch(
        f"/api/v1/config/parametros/{parametro.pk}/", {"valor": "5"}, format="json"
    )

    assert respuesta.status_code == 200, respuesta.data
    assert parametros.obtener_int("DIAS_REMISION_MAX", 0) == 5
    from apps.auditoria.models import AuditoriaGestion

    assert AuditoriaGestion.objects.filter(
        accion="EDITAR_PARAMETRO", detalle__clave="DIAS_REMISION_MAX"
    ).exists()


@pytest.mark.django_db
def test_patch_parametro_con_valor_vacio_falla(api_autenticada):
    parametro = ParametroSistema.objects.create(clave="X", valor="1")
    respuesta = api_autenticada.patch(
        f"/api/v1/config/parametros/{parametro.pk}/", {"valor": "  "}, format="json"
    )
    assert respuesta.status_code == 400


@pytest.mark.django_db
def test_colaborador_no_puede_editar_parametros(api, colaborador_rol):
    parametro = ParametroSistema.objects.create(clave="X", valor="1")
    api.force_authenticate(colaborador_rol)
    respuesta = api.patch(
        f"/api/v1/config/parametros/{parametro.pk}/", {"valor": "2"}, format="json"
    )
    assert respuesta.status_code == 403


@pytest.mark.django_db
def test_crear_y_editar_tramos_con_validacion(api_autenticada):
    respuesta = api_autenticada.post(
        "/api/v1/config/reconocimiento/",
        {"dia_desde": 1, "dia_hasta": 2, "porcentaje": "150", "responsable": "SERTESA"},
        format="json",
    )
    assert respuesta.status_code == 400

    respuesta = api_autenticada.post(
        "/api/v1/config/reconocimiento/",
        {"dia_desde": 1, "dia_hasta": 2, "porcentaje": "100", "responsable": "SERTESA"},
        format="json",
    )
    assert respuesta.status_code == 201, respuesta.data
    tramo_id = respuesta.data["id"]

    respuesta = api_autenticada.patch(
        f"/api/v1/config/reconocimiento/{tramo_id}/",
        {"porcentaje": "90"},
        format="json",
    )
    assert respuesta.status_code == 200
    assert ParametroReconocimiento.objects.get(pk=tramo_id).porcentaje == Decimal("90")

    respuesta = api_autenticada.delete(f"/api/v1/config/reconocimiento/{tramo_id}/")
    assert respuesta.status_code == 204


@pytest.mark.django_db
def test_get_parametros_y_tramos(api_autenticada):
    ParametroSistema.objects.create(clave="UMBRALES_DIAS", valor="90,120")
    ParametroReconocimientoFactory()
    respuesta = api_autenticada.get("/api/v1/config/parametros/")
    assert respuesta.status_code == 200
    assert respuesta.data["results"][0]["clave"] == "UMBRALES_DIAS"
    respuesta = api_autenticada.get("/api/v1/config/reconocimiento/")
    assert respuesta.status_code == 200

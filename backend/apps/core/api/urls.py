from django.urls import path

from . import views

urlpatterns = [
    path("config/parametros/", views.ParametrosView.as_view(), name="config-parametros"),
    path(
        "config/parametros/<int:pk>/",
        views.ParametroSistemaUpdateView.as_view(),
        name="config-parametro-detalle",
    ),
    path(
        "config/reconocimiento/",
        views.ReconocimientoConfigView.as_view(),
        name="config-reconocimiento",
    ),
    path(
        "config/reconocimiento/<int:pk>/",
        views.ParametroReconocimientoUpdateView.as_view(),
        name="config-reconocimiento-detalle",
    ),
    path("salud/", views.salud, name="salud"),
]

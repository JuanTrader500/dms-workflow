from django.contrib import admin

from .models import (
    EscalamientoCartera,
    GestionJuridica,
    ReconocimientoEconomico,
    RequerimientoCobro,
    SeguimientoCobro,
)

for modelo in (
    SeguimientoCobro,
    ReconocimientoEconomico,
    RequerimientoCobro,
    EscalamientoCartera,
    GestionJuridica,
):
    admin.site.register(modelo)

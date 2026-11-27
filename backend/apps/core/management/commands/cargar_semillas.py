"""Carga idempotente de datos de configuración y datos demo.

Solo se siembran datos presentes en el documento fuente (SRS). Todo lo demás debe
completarse desde la configuración editable (RNF-008) — no inventar valores.

Fase 0: las semillas viven en `<app>/seeds.py`; este comando solo las orquesta.
"""

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.core import seeds as seeds_core
from apps.entidades import seeds as seeds_entidades
from apps.incapacidades import seeds as seeds_incapacidades
from apps.usuarios import seeds as seeds_usuarios


class Command(BaseCommand):
    help = "Carga semillas de configuración (y usuarios demo si SEED_DEMO=1)."

    def handle(self, *args, **opciones):
        seeds_core.sembrar()
        seeds_entidades.sembrar()
        seeds_incapacidades.sembrar()
        if settings.SEED_DEMO:
            seeds_usuarios.sembrar(self.stdout)
        self.stdout.write(self.style.SUCCESS("Semillas cargadas."))

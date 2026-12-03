"""Semillas de entidades y plazos de transcripción (RF-009, RN-006, RN-007)."""

from apps.core.enums import TipoCaso, TipoEntidad
from apps.entidades.models import EntidadEPSARL, PlazoTranscripcion

# RN-006: SOS, Sanitas y Famisanar transcriben solo por correo.
ENTIDADES = {"SOS": True, "Sanitas": True, "Famisanar": True, "Salud Total": False}


def sembrar() -> None:
    objetos = {}
    for nombre, por_correo in ENTIDADES.items():
        objetos[nombre], _ = EntidadEPSARL.objects.get_or_create(
            nombre=nombre,
            defaults={"tipo": TipoEntidad.EPS, "transcripcion_por_correo": por_correo},
        )
    # Plazos conocidos del documento fuente
    PlazoTranscripcion.objects.get_or_create(
        entidad=objetos["Salud Total"],
        tipo_caso=TipoCaso.ACCIDENTE_TRANSITO,
        defaults={"plazo_dias": 15},
    )
    PlazoTranscripcion.objects.get_or_create(
        entidad=objetos["Sanitas"], tipo_caso=None, defaults={"plazo_dias": 3 * 365}
    )
    for entidad in objetos.values():  # licencias de paternidad: 30 días calendario en todas las EPS
        PlazoTranscripcion.objects.get_or_create(
            entidad=entidad, tipo_caso=TipoCaso.LICENCIA_PATERNIDAD, defaults={"plazo_dias": 30}
        )

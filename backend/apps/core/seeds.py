"""Semillas de configuración de `core` (RNF-008). Idempotentes."""

from decimal import Decimal

from apps.core.enums import ResponsablePago
from apps.core.models import ParametroReconocimiento, ParametroSistema

PARAMETROS = [
    ("IA_UMBRAL_CONFIANZA", "0.85", "Confianza mínima para aceptar una extracción (decisión 10)"),
    ("DIAS_PLAZO_SUBSANACION", "3", "Días hábiles para subsanar documentación (RN-005)"),
    ("DIAS_REMISION_MAX", "2", "Días máximos de remisión del colaborador (RN-003)"),
    ("DIAS_ESCALAMIENTO_CARTERA", "180", "Días sin pago para escalar a Cartera (RN-015)"),
    ("UMBRALES_DIAS", "90,120,150,180", "Umbrales de alerta de incapacidad prolongada (RN-014)"),
    (
        "DIAS_ALERTA_PREVIA_TRANSCRIPCION",
        "5",
        "Antelación de la alerta de vencimiento (valor inicial propuesto, parametrizable)",
    ),
    ("DIAS_REPORTE_AUSENTISMO", "3", "Primeros días del mes para remitir el reporte (RN-017)"),
]

TRAMOS = [
    (1, 2, "100", ResponsablePago.SERTESA),
    (3, 90, "67", ResponsablePago.EPS),
    (91, 180, "50", ResponsablePago.EPS),
    (181, None, "0", ResponsablePago.COLABORADOR),
]


def sembrar() -> None:
    for clave, valor, descripcion in PARAMETROS:
        ParametroSistema.objects.get_or_create(
            clave=clave, defaults={"valor": valor, "descripcion": descripcion}
        )
    for desde, hasta, pct, responsable in TRAMOS:
        ParametroReconocimiento.objects.get_or_create(
            dia_desde=desde,
            defaults={"dia_hasta": hasta, "porcentaje": Decimal(pct), "responsable": responsable},
        )

"""Jobs programados, un archivo por job (Fase 0).

Todos los jobs son idempotentes y auditan como "Sistema" (usuario=None).
`runscheduler` importa este paquete, así que los nombres públicos no cambian.
"""

from .escalamiento import escalamiento_cartera
from .reportes import reporte_ausentismo
from .subsanacion import plazo_subsanacion
from .transcripcion import alertas_transcripcion
from .umbrales import alertas_umbral_dias

__all__ = [
    "alertas_transcripcion",
    "alertas_umbral_dias",
    "escalamiento_cartera",
    "plazo_subsanacion",
    "reporte_ausentismo",
]

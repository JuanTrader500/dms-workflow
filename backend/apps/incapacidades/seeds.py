"""Semillas de reglas documentales (RN-004)."""

from apps.core.enums import TipoCaso, TipoDocumento
from apps.incapacidades.models import ReglaDocumental


def sembrar() -> None:
    """Semilla PROVISIONAL (editable): el SRS no lista el detalle por tipo, solo el FURIPS de tránsito."""
    for tipo in TipoCaso.values:
        ReglaDocumental.objects.get_or_create(
            tipo_caso=tipo,
            tipo_documento=TipoDocumento.CERTIFICADO_INCAPACIDAD,
            defaults={"obligatorio": True},
        )
    ReglaDocumental.objects.get_or_create(
        tipo_caso=TipoCaso.ACCIDENTE_TRANSITO,
        tipo_documento=TipoDocumento.FURIPS,
        defaults={"obligatorio": True},
    )
    for tipo in (TipoCaso.LICENCIA_MATERNIDAD, TipoCaso.LICENCIA_PATERNIDAD):
        ReglaDocumental.objects.get_or_create(
            tipo_caso=tipo,
            tipo_documento=TipoDocumento.REGISTRO_CIVIL,
            defaults={"obligatorio": True},
        )

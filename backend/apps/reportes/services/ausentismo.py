"""Reporte mensual de ausentismo para SG-SST (RF-021, RN-017)."""

from __future__ import annotations

import csv
import io

from django.core.files.base import ContentFile
from django.db.models import Q

from apps.auditoria.services.registrar import registrar
from apps.conciliacion.services.conciliar import rango_periodo
from apps.core.enums import RolUsuario
from apps.core.services import parametros
from apps.notificaciones.services.destinatarios import usuarios_por_roles
from apps.notificaciones.services.enviar import notificar
from apps.reportes.models import ReporteAusentismo

ENCABEZADOS = [
    "caso",
    "colaborador",
    "identificacion",
    "tipo_caso",
    "entidad",
    "fecha_inicio",
    "fecha_fin",
    "dias",
    "estado",
]


def _csv(casos) -> bytes:
    salida = io.StringIO()
    escritor = csv.writer(salida)
    escritor.writerow(ENCABEZADOS)
    for caso in casos:
        escritor.writerow(
            [
                caso.pk,
                caso.colaborador.nombre,
                caso.colaborador.identificacion,
                caso.tipo_caso,
                caso.entidad.nombre if caso.entidad_id else "",
                caso.fecha_inicio,
                caso.fecha_fin or "",
                caso.dias_incapacidad or "",
                caso.estado,
            ]
        )
    return salida.getvalue().encode("utf-8")


def generar_reporte(periodo: str, usuario=None) -> ReporteAusentismo:
    """RF-021: casos que tocan el mes, exportados a CSV (sin datos clínicos)."""
    from apps.incapacidades.models import Incapacidad

    inicio, fin = rango_periodo(periodo)
    casos = list(
        Incapacidad.objects.select_related("colaborador", "entidad")
        .filter(fecha_inicio__lte=fin)
        .filter(Q(fecha_fin__isnull=True) | Q(fecha_fin__gte=inicio))
        .order_by("fecha_inicio")
    )
    reporte, _ = ReporteAusentismo.objects.get_or_create(periodo=periodo)
    if reporte.archivo:
        reporte.archivo.delete(save=False)
    reporte.archivo.save(f"ausentismo-{periodo}.csv", ContentFile(_csv(casos)), save=False)
    reporte.save()
    reporte.incapacidades.set(casos)
    registrar(
        usuario=usuario,
        accion="REPORTE_AUSENTISMO",
        detalle={"reporte": reporte.pk, "periodo": periodo, "casos": len(casos)},
    )
    return reporte


def enviar_a_sgsst(reporte) -> None:
    """RF-021: notifica el reporte al SG-SST (líderes/administración) y marca el envío."""
    if reporte.enviado_sgsst:
        return
    destinatarios = usuarios_por_roles(RolUsuario.LIDER, RolUsuario.AUXILIAR_ADMIN_PERSONAL)
    dias = parametros.obtener_int("DIAS_REPORTE_AUSENTISMO", 3)
    notificar(
        destinatarios,
        f"Reporte de ausentismo {reporte.periodo} disponible. "
        f"Recuerde remitirlo al SG-SST dentro de los primeros {dias} días del mes.",
        asunto=f"Reporte de ausentismo {reporte.periodo}",
    )
    reporte.enviado_sgsst = True
    reporte.save(update_fields=["enviado_sgsst", "actualizado_en"])
    registrar(
        accion="ENVIAR_REPORTE_AUSENTISMO",
        detalle={
            "reporte": reporte.pk,
            "periodo": reporte.periodo,
            "destinatarios": len(destinatarios),
        },
    )

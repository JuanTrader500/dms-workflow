"""Cobro persuasivo (RF-018, RN-011, RN-015)."""

from __future__ import annotations

from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.cobro.models import RequerimientoCobro
from apps.core.enums import RolUsuario
from apps.core.exceptions import DominioError
from apps.notificaciones.services.destinatarios import usuarios_por_roles
from apps.notificaciones.services.enviar import notificar

MAXIMO_REQUERIMIENTOS = 2


def registrar_requerimiento(
    incapacidad, fundamento_hecho: str, fundamento_derecho: str, usuario
) -> RequerimientoCobro:
    """RF-018: registra hasta dos requerimientos; el primero fija `fecha_inicio_cobro`."""
    if not (fundamento_hecho or "").strip() or not (fundamento_derecho or "").strip():
        raise DominioError("El requerimiento requiere fundamento de hecho y de derecho.")
    existentes = RequerimientoCobro.objects.filter(incapacidad=incapacidad).count()
    if existentes >= MAXIMO_REQUERIMIENTOS:
        raise DominioError("Ya se registraron los dos requerimientos del caso (RF-018).")

    hoy = timezone.localdate()
    requerimiento = RequerimientoCobro.objects.create(
        incapacidad=incapacidad,
        numero=existentes + 1,
        fecha=hoy,
        fundamento_hecho=fundamento_hecho.strip(),
        fundamento_derecho=fundamento_derecho.strip(),
    )
    if not incapacidad.fecha_inicio_cobro:
        incapacidad.fecha_inicio_cobro = hoy
        incapacidad.save(update_fields=["fecha_inicio_cobro", "actualizado_en"])

    notificar(
        usuarios_por_roles(RolUsuario.CARTERA),
        f"Requerimiento {requerimiento.numero} registrado para el caso #{incapacidad.pk}.",
        incapacidad=incapacidad,
        asunto="Cobro persuasivo",
    )
    registrar(
        usuario=usuario,
        accion="REQUERIMIENTO_COBRO",
        incapacidad=incapacidad,
        detalle={"requerimiento": requerimiento.pk, "numero": requerimiento.numero},
    )
    return requerimiento

"""Seguimiento semanal de cobro (RF-016, RN-010, RN-015)."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.cobro.models import SeguimientoCobro
from apps.core.enums import EstadoCaso, EstadoCobro
from apps.core.exceptions import DominioError
from apps.incapacidades.services.estados import cambiar_estado, es_transicion_valida

PLAZO_MAXIMO_COBRO_DIAS = 3 * 365


def _a_decimal(valor) -> Decimal:
    try:
        saldo = Decimal(str(valor or "0"))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise DominioError("El saldo debe ser un valor numérico.") from exc
    if saldo < 0:
        raise DominioError("El saldo no puede ser negativo.")
    return saldo


def _marcar_pagado(incapacidad, usuario) -> None:
    if incapacidad.estado == EstadoCaso.COBRADA:
        cambiar_estado(incapacidad, EstadoCaso.PAGADA, usuario, "Pago registrado en seguimiento")
    elif incapacidad.estado == EstadoCaso.TRANSCRITA and es_transicion_valida(
        incapacidad.estado, EstadoCaso.COBRADA
    ):
        cambiar_estado(incapacidad, EstadoCaso.COBRADA, usuario, "Pago registrado en seguimiento")
        cambiar_estado(incapacidad, EstadoCaso.PAGADA, usuario, "Pago registrado en seguimiento")


def registrar_seguimiento(incapacidad, estado: str, saldo, evidencia, usuario) -> SeguimientoCobro:
    """RF-016: añade un registro de seguimiento y refleja el pago cuando corresponde."""
    estado = (estado or "").upper()
    if estado not in EstadoCobro.values:
        raise DominioError("El estado de cobro no es válido.")
    saldo_decimal = _a_decimal(saldo)
    hoy = timezone.localdate()

    seguimiento = SeguimientoCobro(
        incapacidad=incapacidad,
        fecha=hoy,
        estado=estado,
        saldo_adeudado=saldo_decimal,
        registrado_por=usuario if getattr(usuario, "pk", None) else None,
    )
    if evidencia is not None:
        seguimiento.evidencia.save(
            getattr(evidencia, "name", "seguimiento.pdf"), evidencia, save=False
        )
    seguimiento.save()

    if not incapacidad.fecha_inicio_cobro:
        incapacidad.fecha_inicio_cobro = hoy
        incapacidad.save(update_fields=["fecha_inicio_cobro", "actualizado_en"])

    if estado == EstadoCobro.PAGADO:
        _marcar_pagado(incapacidad, usuario)

    dias_gestion = (hoy - incapacidad.fecha_inicio_cobro).days
    if (
        dias_gestion > PLAZO_MAXIMO_COBRO_DIAS
        and saldo_decimal > 0
        and incapacidad.estado != EstadoCaso.PAGADA
    ):
        registrar(
            accion="PLAZO_MAXIMO_COBRO_VENCIDO",
            incapacidad=incapacidad,
            detalle={"dias": dias_gestion, "saldo": str(saldo_decimal)},
        )

    registrar(
        usuario=usuario,
        accion="SEGUIMIENTO_COBRO",
        incapacidad=incapacidad,
        detalle={
            "seguimiento": seguimiento.pk,
            "estado": estado,
            "saldo": str(saldo_decimal),
            "plazo_vencido": dias_gestion > PLAZO_MAXIMO_COBRO_DIAS,
        },
    )
    return seguimiento


def plazo_maximo_vencido(incapacidad, hoy=None) -> bool:
    """RN-010: más de 3 años desde el primer requerimiento sin pago."""
    if not incapacidad.fecha_inicio_cobro:
        return False
    hoy = hoy or timezone.localdate()
    return (hoy - incapacidad.fecha_inicio_cobro) > timedelta(days=PLAZO_MAXIMO_COBRO_DIAS)

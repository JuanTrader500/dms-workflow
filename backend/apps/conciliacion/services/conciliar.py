"""Apoyo a la conciliación con Contabilidad/Tesorería (RF-022, RN-012)."""

from __future__ import annotations

import calendar
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from django.db.models import Q

from apps.auditoria.services.registrar import registrar
from apps.conciliacion.models import ConciliacionContable
from apps.core.enums import EstadoCaso, RolUsuario
from apps.core.exceptions import DominioError
from apps.entidades.models import EntidadEPSARL
from apps.notificaciones.services.destinatarios import usuarios_por_roles
from apps.notificaciones.services.enviar import notificar

PATRON_PERIODO = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def rango_periodo(periodo: str) -> tuple[date, date]:
    if not PATRON_PERIODO.match(periodo or ""):
        raise DominioError("El periodo debe tener formato AAAA-MM.")
    anio, mes = (int(parte) for parte in periodo.split("-"))
    ultimo = calendar.monthrange(anio, mes)[1]
    return date(anio, mes, 1), date(anio, mes, ultimo)


def _entidad(valor):
    if valor in (None, ""):
        return None
    if isinstance(valor, EntidadEPSARL):
        return valor
    if isinstance(valor, int) or str(valor).isdigit():
        return EntidadEPSARL.objects.filter(pk=int(valor)).first()
    return EntidadEPSARL.objects.filter(nombre__iexact=str(valor)).first()


def _decimal(valor) -> Decimal:
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise DominioError("El valor consignado debe ser numérico.") from exc
    if numero <= 0:
        raise DominioError("El valor consignado debe ser mayor que cero.")
    return numero


def cruzar_pagos(
    periodo: str, valores_consignados: list[dict], usuario
) -> list[ConciliacionContable]:
    """RF-022: cruza cada consignación con casos PAGADA del periodo.

    Una consignación sin coincidencias queda `pendiente_identificar` y notifica a Contabilidad.
    Devuelve las conciliaciones creadas.
    """
    from apps.incapacidades.models import Incapacidad

    inicio, fin = rango_periodo(periodo)
    if isinstance(valores_consignados, dict):
        valores_consignados = [valores_consignados]
    if not valores_consignados:
        raise DominioError("Debe registrar al menos una consignación.")

    creadas: list[ConciliacionContable] = []
    for item in valores_consignados:
        valor = _decimal(item.get("valor"))
        identificacion = (item.get("identificacion") or "").strip()
        entidad = _entidad(item.get("entidad"))

        casos = Incapacidad.objects.filter(
            estado=EstadoCaso.PAGADA,
            fecha_inicio__lte=fin,
        ).filter(Q(fecha_fin__isnull=True) | Q(fecha_fin__gte=inicio))
        if identificacion:
            casos = casos.filter(colaborador__identificacion=identificacion)
        if entidad is not None:
            casos = casos.filter(entidad=entidad)
        casos = list(casos)

        conciliacion = ConciliacionContable.objects.create(
            periodo=periodo,
            entidad=entidad,
            valor_consignado=valor,
            identificado=bool(casos),
            pendiente_identificar=not bool(casos),
        )
        if casos:
            conciliacion.incapacidades.set(casos)
        else:
            notificar(
                usuarios_por_roles(RolUsuario.CONTABILIDAD),
                f"Consignación de {valor} del periodo {periodo} no pudo identificarse.",
                asunto="Conciliación pendiente",
            )
        registrar(
            usuario=usuario,
            accion="CONCILIACION",
            detalle={
                "conciliacion": conciliacion.pk,
                "periodo": periodo,
                "valor": str(valor),
                "identificado": conciliacion.identificado,
                "casos": [caso.pk for caso in casos],
            },
        )
        creadas.append(conciliacion)
    return creadas

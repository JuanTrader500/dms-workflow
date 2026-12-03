"""Registro del caso (RF-001, RN-001..RN-003)."""

from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.core.enums import CanalRecepcion, EstadoCaso, TipoCaso
from apps.core.exceptions import ColaboradorNoEncontrado, DominioError, TipoCasoNoReconocido
from apps.core.services import parametros
from apps.incapacidades.models import Incapacidad
from apps.usuarios.models import Colaborador

from .checklist import generar_checklist


def registrar_incapacidad(
    *,
    colaborador_id: int,
    tipo_caso: str,
    fecha_inicio,
    canal: str,
    fecha_fin=None,
    fecha_expedicion=None,
    fecha_remision=None,
    usuario=None,
):
    """RF-001: registra el caso, calcula la remisión tardía y genera el checklist.

    Todo ocurre en una transacción. La remisión tardía (RN-003) se marca pero
    **no bloquea** el registro. Audita el alta (RF-024).
    """
    colaborador = Colaborador.objects.filter(pk=colaborador_id, activo=True).first()
    if colaborador is None:
        raise ColaboradorNoEncontrado()

    if tipo_caso not in TipoCaso.values:
        raise TipoCasoNoReconocido(f"Tipo de caso no reconocido: {tipo_caso}.")
    if canal not in CanalRecepcion.values:
        raise DominioError(f"Canal de recepción no válido: {canal}.")
    if fecha_fin is not None and fecha_fin < fecha_inicio:
        raise DominioError("La fecha de fin no puede ser anterior a la fecha de inicio.")

    fecha_remision = fecha_remision or timezone.localdate()
    max_dias_remision = parametros.obtener_int("DIAS_REMISION_MAX", 2)
    remision_tardia = (fecha_remision - fecha_inicio).days > max_dias_remision
    dias_incapacidad = (fecha_fin - fecha_inicio).days + 1 if fecha_fin else None

    with transaction.atomic():
        incapacidad = Incapacidad.objects.create(
            colaborador=colaborador,
            tipo_caso=tipo_caso,
            canal=canal,
            estado=EstadoCaso.REGISTRADA,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            dias_incapacidad=dias_incapacidad,
            fecha_expedicion=fecha_expedicion,
            fecha_remision=fecha_remision,
            remision_tardia=remision_tardia,
            responsable_actual=usuario if getattr(usuario, "pk", None) else None,
        )
        generar_checklist(incapacidad)
        registrar(
            usuario=usuario,
            accion="REGISTRO_INCAPACIDAD",
            incapacidad=incapacidad,
            detalle={
                "colaborador": colaborador.identificacion,
                "tipo_caso": tipo_caso,
                "canal": canal,
                "remision_tardia": remision_tardia,
            },
        )
    return incapacidad

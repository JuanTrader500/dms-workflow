"""Plazo de subsanación y avisos (RF-005, RN-005, decisión 6)."""

from __future__ import annotations

from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.core.enums import EstadoCaso, RolUsuario
from apps.core.exceptions import DominioError
from apps.core.services import parametros
from apps.core.utils.dias_habiles import sumar_dias_habiles
from apps.incapacidades.models import AvisoSubsanacion
from apps.incapacidades.services.estados import cambiar_estado, es_transicion_valida
from apps.notificaciones.services.enviar import notificar


def emitir_aviso(incapacidad, numero: int) -> None:
    """Crea el aviso con `fecha_limite = +3 días hábiles` y notifica por correo + sistema."""
    if numero not in (1, 2):
        raise DominioError("El número de aviso debe ser 1 o 2 (RN-005).")

    dias = parametros.obtener_int("DIAS_PLAZO_SUBSANACION", 3)
    hoy = timezone.localdate()
    aviso, creado = AvisoSubsanacion.objects.get_or_create(
        incapacidad=incapacidad,
        numero=numero,
        defaults={
            "fecha_envio": hoy,
            "fecha_limite": sumar_dias_habiles(hoy, dias, parametros.festivos()),
        },
    )
    if not creado:
        return

    destinatarios = []
    usuario_colaborador = getattr(incapacidad.colaborador, "usuario", None)
    if usuario_colaborador is not None:
        destinatarios.append(usuario_colaborador)
    else:
        from apps.usuarios.models import Usuario

        destinatarios.extend(
            Usuario.objects.filter(rol=RolUsuario.AUXILIAR_ADMIN_PERSONAL, is_active=True)
        )

    notificar(
        destinatarios,
        f"Aviso {numero} de subsanación del caso #{incapacidad.pk}: "
        f"complete la documentación antes del {aviso.fecha_limite}.",
        incapacidad=incapacidad,
        asunto="Subsanación documental",
    )
    registrar(
        accion="EMITIR_AVISO_SUBSANACION",
        incapacidad=incapacidad,
        detalle={"aviso": numero, "fecha_limite": str(aviso.fecha_limite)},
    )


def procesar_plazos_vencidos(hoy) -> int:
    """Job diario: aviso 1 vencido => aviso 2; aviso 2 vencido => decisión administrativa.

    Nunca da de baja el caso (decisión 6 del SRS).
    """
    procesados = 0
    vencidos = AvisoSubsanacion.objects.filter(
        fecha_limite__lt=hoy, respondido=False
    ).select_related("incapacidad")
    for aviso in vencidos:
        incapacidad = aviso.incapacidad
        if aviso.numero == 1:
            if not AvisoSubsanacion.objects.filter(incapacidad=incapacidad, numero=2).exists():
                emitir_aviso(incapacidad, 2)
                procesados += 1
        elif es_transicion_valida(incapacidad.estado, EstadoCaso.PENDIENTE_DECISION_ADMIN):
            cambiar_estado(
                incapacidad,
                EstadoCaso.PENDIENTE_DECISION_ADMIN,
                None,
                "Plazo de subsanación vencido (RN-005)",
            )
            procesados += 1
            registrar(
                accion="SUBSANACION_VENCIDA",
                incapacidad=incapacidad,
                detalle={"aviso": 2},
            )
    return procesados

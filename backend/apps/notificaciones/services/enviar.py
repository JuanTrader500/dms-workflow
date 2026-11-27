"""Envío de notificaciones con canal dual y reintentos (RNF-002, decisión 8)."""

from __future__ import annotations

import logging
import time

from django.conf import settings
from django.core.mail import send_mail

from apps.auditoria.services.registrar import registrar
from apps.notificaciones.models import Notificacion

log = logging.getLogger(__name__)

MAX_REINTENTOS = 3
BACKOFF_SEGUNDOS = (1, 2, 4)
LARGO_MENSAJE = 300


def _enviar_correo(notificacion) -> bool:
    destinatario = notificacion.destinatario
    if not destinatario.email:
        return False

    for intento in range(1, MAX_REINTENTOS + 2):  # intento inicial + 3 reintentos
        try:
            send_mail(
                getattr(notificacion, "_asunto", "DMS Workflow"),
                notificacion.mensaje,
                settings.DEFAULT_FROM_EMAIL,
                [destinatario.email],
                fail_silently=False,
            )
            notificacion.correo_enviado = True
            notificacion.intentos_correo = intento
            notificacion.save(update_fields=["correo_enviado", "intentos_correo", "actualizado_en"])
            return True
        except Exception as exc:  # SMTP caído, timeout, credenciales
            notificacion.intentos_correo = intento
            log.warning(
                "Fallo correo a %s (intento %s): %s", destinatario.pk, intento, type(exc).__name__
            )
            if intento <= MAX_REINTENTOS:
                time.sleep(BACKOFF_SEGUNDOS[min(intento - 1, len(BACKOFF_SEGUNDOS) - 1)])

    notificacion.save(update_fields=["intentos_correo", "actualizado_en"])
    return False


def notificar(destinatarios, mensaje: str, incapacidad=None, asunto: str = "DMS Workflow") -> int:
    """Crea la notificación en sistema y envía correo con reintentos.

    La notificación en sistema se guarda **antes** de intentar el correo, de modo
    que un fallo del canal de correo nunca pierde el aviso. Devuelve cuántas
    notificaciones en sistema se crearon.
    """
    unicos = []
    vistos = set()
    for destinatario in destinatarios or []:
        if destinatario is None or not getattr(destinatario, "pk", None):
            continue
        if destinatario.pk in vistos:
            continue
        vistos.add(destinatario.pk)
        unicos.append(destinatario)

    creadas = 0
    for destinatario in unicos:
        notificacion = Notificacion.objects.create(
            destinatario=destinatario,
            incapacidad=incapacidad,
            mensaje=(mensaje or "")[:LARGO_MENSAJE],
        )
        notificacion._asunto = asunto
        _enviar_correo(notificacion)
        creadas += 1

    if creadas and incapacidad is not None:
        registrar(
            accion="NOTIFICAR",
            incapacidad=incapacidad,
            detalle={"destinatarios": creadas, "asunto": asunto},
        )
    return creadas

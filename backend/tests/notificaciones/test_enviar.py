"""RNF-002: notificación dual con reintentos y sin pérdida en sistema."""

import pytest
from django.core import mail

from apps.notificaciones.models import Notificacion
from apps.notificaciones.services import enviar
from tests.factories import IncapacidadFactory, UsuarioFactory


@pytest.mark.django_db
def test_crea_en_sistema_y_envia_correo():
    usuario = UsuarioFactory()
    incapacidad = IncapacidadFactory()

    creadas = enviar.notificar(
        [usuario], "Mensaje de prueba", incapacidad=incapacidad, asunto="Prueba"
    )

    assert creadas == 1
    notificacion = Notificacion.objects.get(destinatario=usuario)
    assert notificacion.correo_enviado is True
    assert notificacion.intentos_correo == 1
    assert len(mail.outbox) == 1
    assert mail.outbox[0].subject == "Prueba"


@pytest.mark.django_db
def test_destinatarios_duplicados_se_deduplican():
    usuario = UsuarioFactory()
    assert enviar.notificar([usuario, usuario], "Hola") == 1


@pytest.mark.django_db
def test_fallo_de_correo_no_pierde_notificacion_en_sistema(monkeypatch):
    usuario = UsuarioFactory()
    monkeypatch.setattr(
        enviar, "send_mail", lambda *a, **k: (_ for _ in ()).throw(OSError("SMTP caído"))
    )
    monkeypatch.setattr(enviar.time, "sleep", lambda *_: None)

    assert enviar.notificar([usuario], "Hola") == 1

    notificacion = Notificacion.objects.get(destinatario=usuario)
    assert notificacion.correo_enviado is False
    assert notificacion.intentos_correo == enviar.MAX_REINTENTOS + 1


@pytest.mark.django_db
def test_usuario_sin_correo_solo_recibe_en_sistema():
    usuario = UsuarioFactory(email="")
    assert enviar.notificar([usuario], "Hola") == 1
    notificacion = Notificacion.objects.get(destinatario=usuario)
    assert notificacion.correo_enviado is False
    assert notificacion.intentos_correo == 0

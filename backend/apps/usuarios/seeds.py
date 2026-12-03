"""Semillas de usuarios y colaboradores demo (SEED_DEMO=1)."""

from django.conf import settings

from apps.core.enums import RolUsuario
from apps.usuarios.models import Colaborador, Usuario


def sembrar(salida=None) -> None:
    if not settings.DEMO_PASSWORD:
        if salida is not None:
            salida.write("SEED_DEMO activo pero DEMO_PASSWORD vacío: se omiten usuarios demo.")
        return
    for rol in RolUsuario.values:
        nombre = rol.lower()
        usuario, creado = Usuario.objects.get_or_create(
            username=nombre, defaults={"rol": rol, "email": f"{nombre}@demo.local"}
        )
        if creado:
            usuario.set_password(settings.DEMO_PASSWORD)
            usuario.save()
    ficticios = [
        ("1000000001", "Colaborador Ficticio Uno"),
        ("1000000002", "Colaborador Ficticio Dos"),
    ]
    for identificacion, nombre in ficticios:
        Colaborador.objects.get_or_create(
            identificacion=identificacion,
            defaults={
                "nombre": nombre,
                "cargo": "Operario",
                "email": f"{identificacion}@demo.local",
                "activo": True,
            },
        )

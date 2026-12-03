"""Resolución de destinatarios internos para notificaciones."""

from __future__ import annotations


def usuarios_por_roles(*roles):
    """Usuarios activos que tengan alguno de los roles indicados."""
    from apps.usuarios.models import Usuario

    return list(Usuario.objects.filter(is_active=True, rol__in=roles))


def destinatarios_del_caso(incapacidad, roles_internos=None):
    """Colaborador vinculado si existe; si no, los roles internos indicados."""
    from apps.core.enums import RolUsuario

    usuario = getattr(incapacidad.colaborador, "usuario", None)
    if usuario is not None:
        return [usuario]
    return usuarios_por_roles(*(roles_internos or [RolUsuario.AUXILIAR_ADMIN_PERSONAL]))

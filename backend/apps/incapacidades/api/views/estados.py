"""Acciones de la máquina de estados (RF-011). Propiedad del Frente D."""

from rest_framework.decorators import action
from rest_framework.response import Response

from apps.incapacidades.services.estados import cambiar_estado


class EstadosAccionesMixin:
    @action(detail=True, methods=["post"], url_path="transicion")
    def transicion(self, request, pk=None):
        """RF-011: valida y aplica una transición de estado."""
        incapacidad = self.get_object()
        cambiar_estado(
            incapacidad,
            nuevo_estado=request.data.get("estado", ""),
            usuario=request.user,
            motivo=request.data.get("motivo", ""),
        )
        return Response({"estado": incapacidad.estado})

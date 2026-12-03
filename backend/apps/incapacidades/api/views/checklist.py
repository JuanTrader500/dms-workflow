"""Acciones de checklist y completitud (RF-004). Propiedad del Frente A."""

from rest_framework.decorators import action
from rest_framework.response import Response


class ChecklistAccionesMixin:
    @action(detail=True, methods=["post"], url_path="validar-completitud")
    def validar_completitud(self, request, pk=None):
        """RF-004: recalcula el checklist y devuelve los ítems faltantes."""
        from apps.incapacidades.services.checklist import validar_completitud as servicio

        incapacidad = self.get_object()
        faltantes = servicio(incapacidad, usuario=request.user)
        return Response({"completo": not faltantes, "faltantes": faltantes})

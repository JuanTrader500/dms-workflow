from pathlib import Path

from django.http import FileResponse, Http404
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol
from apps.incapacidades.models import Incapacidad
from apps.radicacion.models import Radicacion
from apps.radicacion.services.radicar import registrar_radicacion, registrar_respuesta_entidad

from .serializers import RadicacionSerializer


class RadicacionViewSet(ModelViewSet):
    queryset = Radicacion.objects.select_related("incapacidad").all()
    serializer_class = RadicacionSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]

    def get_queryset(self):
        qs = super().get_queryset()
        incapacidad = self.request.query_params.get("incapacidad")
        if incapacidad:
            qs = qs.filter(incapacidad_id=incapacidad)
        return qs

    def create(self, request, *args, **kwargs):
        """RF-010: multipart con incapacidad, fecha_radicacion, numero_radicado y evidencia."""
        incapacidad = Incapacidad.objects.filter(pk=request.data.get("incapacidad")).first()
        if incapacidad is None:
            return Response({"detalle": "Caso no encontrado."}, status=400)
        radicacion = registrar_radicacion(
            incapacidad,
            fecha_radicacion=request.data.get("fecha_radicacion"),
            numero_radicado=request.data.get("numero_radicado", ""),
            evidencia=request.FILES.get("evidencia"),
            usuario=request.user,
        )
        return Response(RadicacionSerializer(radicacion).data, status=201)

    @action(detail=True, methods=["get"], url_path="evidencia")
    def evidencia(self, request, pk=None):
        """RF-010: entrega el comprobante de radicación con permisos de la API."""
        radicacion = self.get_object()
        if not radicacion.evidencia:
            raise Http404("La radicación no tiene evidencia.")
        return FileResponse(
            radicacion.evidencia.open("rb"),
            as_attachment=False,
            filename=Path(radicacion.evidencia.name).name,
        )

    @action(detail=True, methods=["post"], url_path="respuesta")
    def respuesta(self, request, pk=None):
        """RF-011: registra la respuesta de la entidad."""
        radicacion = self.get_object()
        registrar_respuesta_entidad(
            radicacion,
            respuesta=request.data.get("respuesta", ""),
            causal=request.data.get("causal", ""),
            usuario=request.user,
        )
        radicacion.refresh_from_db()
        return Response(RadicacionSerializer(radicacion).data)

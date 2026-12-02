from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol
from apps.reportes.models import ReporteAusentismo
from apps.reportes.services.ausentismo import enviar_a_sgsst, generar_reporte

from .serializers import ReporteAusentismoSerializer


class ReporteAusentismoViewSet(ModelViewSet):
    queryset = ReporteAusentismo.objects.all()
    serializer_class = ReporteAusentismoSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]

    def get_queryset(self):
        qs = super().get_queryset()
        periodo = self.request.query_params.get("periodo")
        if periodo:
            qs = qs.filter(periodo=periodo)
        return qs

    def create(self, request, *args, **kwargs):
        """RF-021: genera (o regenera) el reporte del periodo indicado."""
        reporte = generar_reporte(request.data.get("periodo", ""), request.user)
        return Response(ReporteAusentismoSerializer(reporte).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="enviar")
    def enviar(self, request, pk=None):
        """RF-021: envía el reporte al SG-SST."""
        reporte = self.get_object()
        enviar_a_sgsst(reporte)
        reporte.refresh_from_db()
        return Response(ReporteAusentismoSerializer(reporte).data)

    @action(detail=True, methods=["get"], url_path="contenido")
    def contenido(self, request, pk=None):
        """Devuelve el CSV como JSON para que el frontend lo descargue con JWT."""
        reporte = self.get_object()
        if not reporte.archivo:
            return Response({"detalle": "El reporte no tiene archivo."}, status=404)
        with reporte.archivo.open("rb") as archivo:
            contenido = archivo.read().decode("utf-8")
        return Response(
            {
                "nombre": f"ausentismo-{reporte.periodo}.csv",
                "contenido": contenido,
            }
        )

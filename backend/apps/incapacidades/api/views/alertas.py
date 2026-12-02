"""Vistas de alertas y reglas documentales (RF-013, RN-004)."""

from rest_framework.viewsets import ModelViewSet

from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol
from apps.incapacidades.models import AlertaPlazo, ReglaDocumental

from ..serializers import AlertaSerializer, ReglaDocumentalSerializer


class AlertaViewSet(ModelViewSet):
    queryset = AlertaPlazo.objects.select_related("incapacidad").all()
    serializer_class = AlertaSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]
    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        incapacidad = self.request.query_params.get("incapacidad")
        if incapacidad:
            qs = qs.filter(incapacidad_id=incapacidad)
        atendida = self.request.query_params.get("atendida")
        if atendida in {"true", "false"}:
            qs = qs.filter(atendida=atendida == "true")
        return qs


class ReglaDocumentalViewSet(ModelViewSet):
    queryset = ReglaDocumental.objects.all()
    serializer_class = ReglaDocumentalSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]

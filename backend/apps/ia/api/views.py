from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol
from apps.ia.models import DatosExtraidos
from apps.ia.services.resolucion import resolver_discrepancia as resolver

from .serializers import DatosExtraidosSerializer


class DatosExtraidosViewSet(ReadOnlyModelViewSet):
    queryset = DatosExtraidos.objects.select_related("documento").all().order_by("-creado_en")
    serializer_class = DatosExtraidosSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]

    def get_queryset(self):
        qs = super().get_queryset()
        incapacidad = self.request.query_params.get("incapacidad")
        if incapacidad:
            qs = qs.filter(documento__incapacidad_id=incapacidad)
        documento = self.request.query_params.get("documento")
        if documento:
            qs = qs.filter(documento_id=documento)
        return qs

    @action(detail=True, methods=["post"], url_path="resolver-discrepancia")
    def resolver_discrepancia(self, request, pk=None):
        """RF-008: {accion: corregir_registro|marcar_extraido_erroneo, valores:{...}}."""
        datos = self.get_object()
        accion = request.data.get("accion", "")
        valores = request.data.get("valores") or {}
        resolver(datos, accion, valores, request.user)
        datos.refresh_from_db()
        return Response(DatosExtraidosSerializer(datos).data, status=status.HTTP_200_OK)


class _EstadoIAPermiso(TienePermisoRol):
    pass


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([_EstadoIAPermiso])
def estado_ia(request):
    """RNF-007: proveedor, disponibilidad y cupo diario de IA."""
    from apps.ia.services.uso import estado_ia as servicio

    return Response(servicio())


estado_ia.cls.roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER]

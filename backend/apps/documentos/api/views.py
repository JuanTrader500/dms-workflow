from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol
from apps.documentos.models import DocumentoSoporte
from apps.documentos.services.almacenamiento import guardar_documento
from apps.incapacidades.models import Incapacidad

from .serializers import DocumentoSerializer


class DocumentoViewSet(ModelViewSet):
    queryset = DocumentoSoporte.objects.all()
    serializer_class = DocumentoSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER, R.GESTION_DOCUMENTAL]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL, R.COLABORADOR]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        incapacidad = self.request.query_params.get("incapacidad")
        if incapacidad:
            qs = qs.filter(incapacidad_id=incapacidad)
        return qs

    def partial_update(self, request, *args, **kwargs):
        """RF-006: cambiar solo el tipo usa el servicio que reetiqueta y audita."""
        if set(request.data.keys()) == {"tipo_documento"}:
            from apps.documentos.services.almacenamiento import etiquetar_tipo

            documento = self.get_object()
            etiquetar_tipo(documento, request.data.get("tipo_documento"), request.user)
            documento.refresh_from_db()
            return Response(DocumentoSerializer(documento).data)
        return super().partial_update(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """RF-003 + RF-006 (multipart: archivo, incapacidad, tipo_documento)."""
        archivo = request.FILES.get("archivo")
        if archivo is None:
            return Response(
                {"detalle": "Debe adjuntar el archivo."}, status=status.HTTP_400_BAD_REQUEST
            )
        incapacidad = Incapacidad.objects.filter(pk=request.data.get("incapacidad")).first()
        if incapacidad is None:
            return Response({"detalle": "Caso no encontrado."}, status=status.HTTP_400_BAD_REQUEST)
        tipo_documento = request.data.get("tipo_documento", "OTRO")
        documento = guardar_documento(incapacidad, archivo, tipo_documento, request.user)
        return Response(DocumentoSerializer(documento).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="extraer")
    def extraer(self, request, pk=None):
        """RF-007: dispara la extracción de IA sobre el documento."""
        from apps.ia.services.extraccion import extraer_datos

        documento = self.get_object()
        datos = extraer_datos(documento, usuario=request.user)
        from apps.ia.api.serializers import DatosExtraidosSerializer

        return Response(DatosExtraidosSerializer(datos).data, status=status.HTTP_200_OK)

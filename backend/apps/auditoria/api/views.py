from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.auditoria.models import AuditoriaGestion
from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol

from .serializers import AuditoriaGestionSerializer


class AuditoriaGestionViewSet(ReadOnlyModelViewSet):
    queryset = AuditoriaGestion.objects.all()
    serializer_class = AuditoriaGestionSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [
        R.AUXILIAR_ADMIN_PERSONAL,
        R.LIDER,
        R.CARTERA,
        R.JURIDICA,
        R.GESTION_DOCUMENTAL,
    ]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]

    def get_queryset(self):
        qs = super().get_queryset()
        incapacidad = self.request.query_params.get("incapacidad")
        if incapacidad:
            qs = qs.filter(incapacidad_id=incapacidad)
        return qs

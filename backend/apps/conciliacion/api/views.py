from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.conciliacion.models import ConciliacionContable
from apps.conciliacion.services.conciliar import cruzar_pagos
from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol

from .serializers import ConciliacionContableSerializer


class ConciliacionContableViewSet(ModelViewSet):
    queryset = ConciliacionContable.objects.select_related("entidad").all().order_by("-creado_en")
    serializer_class = ConciliacionContableSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.CONTABILIDAD]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL, R.CONTABILIDAD]

    def get_queryset(self):
        qs = super().get_queryset()
        periodo = self.request.query_params.get("periodo")
        if periodo:
            qs = qs.filter(periodo=periodo)
        pendientes = self.request.query_params.get("pendiente")
        if pendientes in {"true", "false"}:
            qs = qs.filter(pendiente_identificar=pendientes == "true")
        return qs

    def create(self, request, *args, **kwargs):
        """RF-022: recibe {periodo, valores:[{valor, identificacion, entidad}]}."""
        valores = request.data.get("valores")
        if valores is None:
            valores = [
                {
                    "valor": request.data.get("valor"),
                    "identificacion": request.data.get("identificacion", ""),
                    "entidad": request.data.get("entidad"),
                }
            ]
        conciliaciones = cruzar_pagos(request.data.get("periodo", ""), valores, request.user)
        return Response(
            ConciliacionContableSerializer(conciliaciones, many=True).data,
            status=status.HTTP_201_CREATED,
        )

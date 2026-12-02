from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from apps.cobro.models import (
    EscalamientoCartera,
    GestionJuridica,
    ReconocimientoEconomico,
    RequerimientoCobro,
    SeguimientoCobro,
)
from apps.cobro.services.escalamiento import escalar_a_juridica, registrar_decision_final
from apps.cobro.services.persuasivo import registrar_requerimiento
from apps.cobro.services.seguimiento import registrar_seguimiento
from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol
from apps.incapacidades.models import Incapacidad

from .serializers import (
    EscalamientoCarteraSerializer,
    GestionJuridicaSerializer,
    ReconocimientoEconomicoSerializer,
    RequerimientoCobroSerializer,
    SeguimientoCobroSerializer,
)


def _filtrar_por_caso(qs, request):
    incapacidad = request.query_params.get("incapacidad")
    return qs.filter(incapacidad_id=incapacidad) if incapacidad else qs


class SeguimientoCobroViewSet(ModelViewSet):
    queryset = SeguimientoCobro.objects.select_related("incapacidad").all()
    serializer_class = SeguimientoCobroSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.CARTERA, R.LIDER]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL, R.CARTERA]

    def get_queryset(self):
        return _filtrar_por_caso(super().get_queryset(), self.request)

    def create(self, request, *args, **kwargs):
        """RF-016: el seguimiento pasa por el servicio de dominio."""
        incapacidad = Incapacidad.objects.filter(pk=request.data.get("incapacidad")).first()
        if incapacidad is None:
            return Response({"detalle": "Caso no encontrado."}, status=status.HTTP_400_BAD_REQUEST)
        seguimiento = registrar_seguimiento(
            incapacidad,
            estado=request.data.get("estado", ""),
            saldo=request.data.get("saldo", request.data.get("saldo_adeudado", 0)),
            evidencia=request.FILES.get("evidencia"),
            usuario=request.user,
        )
        return Response(
            SeguimientoCobroSerializer(seguimiento).data, status=status.HTTP_201_CREATED
        )


class ReconocimientoEconomicoViewSet(ReadOnlyModelViewSet):
    queryset = ReconocimientoEconomico.objects.all()
    serializer_class = ReconocimientoEconomicoSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER, R.CARTERA]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]


class RequerimientoCobroViewSet(ModelViewSet):
    queryset = RequerimientoCobro.objects.select_related("incapacidad").all()
    serializer_class = RequerimientoCobroSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.CARTERA, R.JURIDICA]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL, R.CARTERA, R.JURIDICA]

    def get_queryset(self):
        return _filtrar_por_caso(super().get_queryset(), self.request)

    def create(self, request, *args, **kwargs):
        """RF-018: hasta dos requerimientos por caso, auditados."""
        incapacidad = Incapacidad.objects.filter(pk=request.data.get("incapacidad")).first()
        if incapacidad is None:
            return Response({"detalle": "Caso no encontrado."}, status=status.HTTP_400_BAD_REQUEST)
        requerimiento = registrar_requerimiento(
            incapacidad,
            fundamento_hecho=request.data.get("fundamento_hecho", ""),
            fundamento_derecho=request.data.get("fundamento_derecho", ""),
            usuario=request.user,
        )
        return Response(
            RequerimientoCobroSerializer(requerimiento).data,
            status=status.HTTP_201_CREATED,
        )


class EscalamientoCarteraViewSet(ModelViewSet):
    queryset = EscalamientoCartera.objects.select_related("incapacidad").all()
    serializer_class = EscalamientoCarteraSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.CARTERA, R.JURIDICA]
    roles_escritura = [R.CARTERA, R.JURIDICA]

    @action(detail=True, methods=["post"], url_path="juridica")
    def juridica(self, request, pk=None):
        """RF-020: traslada a Jurídica tras agotar la gestión de Cartera."""
        escalamiento = self.get_object()
        if str(request.data.get("gestion_agotada", "")).lower() in {"true", "1", "si", "sí"}:
            escalamiento.gestion_agotada = True
            escalamiento.save(update_fields=["gestion_agotada", "actualizado_en"])
        escalar_a_juridica(escalamiento, request.user)
        return Response(EscalamientoCarteraSerializer(escalamiento).data)


class GestionJuridicaViewSet(ModelViewSet):
    queryset = GestionJuridica.objects.select_related("escalamiento").all()
    serializer_class = GestionJuridicaSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.CARTERA, R.JURIDICA]
    roles_escritura = [R.JURIDICA]

    @action(detail=True, methods=["post"], url_path="decision")
    def decision(self, request, pk=None):
        """RF-020: recuperar o dar de baja."""
        gestion = self.get_object()
        registrar_decision_final(gestion, request.data.get("decision", ""), request.user)
        return Response(GestionJuridicaSerializer(gestion).data)

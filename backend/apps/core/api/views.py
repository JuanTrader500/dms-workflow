"""Configuración editable sin redeploy (RNF-008): lectura, edición y auditoría."""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.auditoria.services.registrar import registrar
from apps.core.enums import RolUsuario
from apps.core.models import ParametroReconocimiento, ParametroSistema
from apps.core.permissions import TienePermisoRol
from apps.core.services import parametros


class ParametroSistemaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParametroSistema
        fields = "__all__"

    def validate_valor(self, valor):
        if not (valor or "").strip():
            raise serializers.ValidationError("El valor no puede estar vacío.")
        return valor.strip()


class ParametroReconocimientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParametroReconocimiento
        fields = "__all__"

    def validate(self, attrs):
        instance = self.instance
        desde = attrs.get("dia_desde", getattr(instance, "dia_desde", None))
        hasta = attrs.get("dia_hasta", getattr(instance, "dia_hasta", None))
        porcentaje = attrs.get("porcentaje", getattr(instance, "porcentaje", None))
        if desde is None or desde < 1:
            raise serializers.ValidationError("El día desde debe ser mayor o igual a 1.")
        if hasta is not None and hasta < desde:
            raise serializers.ValidationError("El día hasta no puede ser menor que el día desde.")
        if porcentaje is None or porcentaje < 0 or porcentaje > 100:
            raise serializers.ValidationError("El porcentaje debe estar entre 0 y 100.")
        return attrs


class ParametrosView(ListAPIView):
    queryset = ParametroSistema.objects.all().order_by("clave")
    serializer_class = ParametroSistemaSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL, RolUsuario.LIDER]
    roles_escritura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL]


class ParametroSistemaUpdateView(RetrieveUpdateAPIView):
    queryset = ParametroSistema.objects.all()
    serializer_class = ParametroSistemaSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL, RolUsuario.LIDER]
    roles_escritura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL]

    def perform_update(self, serializer):
        parametro = serializer.save()
        parametros.invalidar(parametro.clave)
        registrar(
            usuario=self.request.user,
            accion="EDITAR_PARAMETRO",
            detalle={"clave": parametro.clave, "valor": parametro.valor},
        )


class ReconocimientoConfigView(ListCreateAPIView):
    queryset = ParametroReconocimiento.objects.all()
    serializer_class = ParametroReconocimientoSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL, RolUsuario.LIDER]
    roles_escritura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL]

    def perform_create(self, serializer):
        tramo = serializer.save()
        registrar(
            usuario=self.request.user,
            accion="CREAR_TRAMO_RECONOCIMIENTO",
            detalle={
                "tramo": tramo.pk,
                "dia_desde": tramo.dia_desde,
                "dia_hasta": tramo.dia_hasta,
                "porcentaje": str(tramo.porcentaje),
            },
        )


class ParametroReconocimientoUpdateView(RetrieveUpdateDestroyAPIView):
    queryset = ParametroReconocimiento.objects.all()
    serializer_class = ParametroReconocimientoSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL, RolUsuario.LIDER]
    roles_escritura = [RolUsuario.AUXILIAR_ADMIN_PERSONAL]

    def perform_update(self, serializer):
        tramo = serializer.save()
        registrar(
            usuario=self.request.user,
            accion="EDITAR_TRAMO_RECONOCIMIENTO",
            detalle={
                "tramo": tramo.pk,
                "dia_desde": tramo.dia_desde,
                "dia_hasta": tramo.dia_hasta,
                "porcentaje": str(tramo.porcentaje),
                "responsable": tramo.responsable,
            },
        )

    def perform_destroy(self, instance):
        registrar(
            usuario=self.request.user,
            accion="ELIMINAR_TRAMO_RECONOCIMIENTO",
            detalle={"tramo": instance.pk, "dia_desde": instance.dia_desde},
        )
        instance.delete()


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([AllowAny])
def salud(request):
    return Response({"estado": "ok"})

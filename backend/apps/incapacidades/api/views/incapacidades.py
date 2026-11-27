"""Vista principal de casos (RF-001..004, RF-009..011)."""

from rest_framework import mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from apps.core.enums import RolUsuario as R
from apps.core.permissions import TienePermisoRol
from apps.incapacidades.models import Incapacidad
from apps.incapacidades.services.registro import registrar_incapacidad

from ..serializers import IncapacidadCrearSerializer, IncapacidadSerializer
from .checklist import ChecklistAccionesMixin
from .estados import EstadosAccionesMixin


class IncapacidadViewSet(
    ChecklistAccionesMixin,
    EstadosAccionesMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    GenericViewSet,
):
    """Listado/detalle (RF-001..004). La creación pasa por el servicio `registrar_incapacidad`."""

    queryset = Incapacidad.objects.select_related("colaborador", "entidad", "checklist").all()
    serializer_class = IncapacidadSerializer
    permission_classes = [TienePermisoRol]
    roles_lectura = [R.AUXILIAR_ADMIN_PERSONAL, R.LIDER, R.CARTERA, R.JURIDICA, R.COLABORADOR]
    roles_escritura = [R.AUXILIAR_ADMIN_PERSONAL]

    def get_queryset(self):
        qs = super().get_queryset()
        for campo in ("estado", "entidad", "tipo_caso"):
            valor = self.request.query_params.get(campo)
            if valor:
                qs = qs.filter(**{campo: valor})
        return qs

    def create(self, request):
        """RF-001: registro orquestado por el servicio de dominio."""
        entrada = IncapacidadCrearSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        incapacidad = registrar_incapacidad(**entrada.validated_data, usuario=request.user)
        return Response(IncapacidadSerializer(incapacidad).data, status=201)

    @action(detail=True, methods=["post"], url_path="asociar-entidad")
    def asociar_entidad(self, request, pk=None):
        """RF-009: asocia EPS/ARL y calcula el plazo de transcripción."""
        from apps.entidades.models import EntidadEPSARL
        from apps.entidades.services.plazos import asociar_entidad as servicio

        entidad = EntidadEPSARL.objects.filter(pk=request.data.get("entidad")).first()
        if entidad is None:
            return Response({"detalle": "Entidad no encontrada."}, status=400)
        incapacidad = self.get_object()
        servicio(incapacidad, entidad, usuario=request.user)
        return Response(
            {
                "entidad": entidad.pk,
                "fecha_limite_transcripcion": incapacidad.fecha_limite_transcripcion,
            }
        )

    @action(detail=True, methods=["get", "post"], url_path="reconocimiento")
    def reconocimiento(self, request, pk=None):
        """RF-017: calcula o devuelve el desglose de reconocimiento económico."""
        from apps.cobro.services.reconocimiento import guardar_reconocimiento

        incapacidad = self.get_object()
        if request.method == "POST":
            guardar_reconocimiento(incapacidad, ibc=request.data.get("ibc"), usuario=request.user)
        reconocimiento = getattr(incapacidad, "reconocimiento", None)
        if reconocimiento is None:
            return Response({"detalle": "El caso no tiene reconocimiento calculado."}, status=404)
        from apps.cobro.api.serializers import ReconocimientoEconomicoSerializer

        return Response(ReconocimientoEconomicoSerializer(reconocimiento).data)

    @action(detail=False, methods=["get"], url_path="resumen")
    def resumen(self, request):
        """Conteos para el tablero de la pantalla Resumen (RF-001, Frente F)."""
        from django.db.models import Count

        from apps.incapacidades.models import AlertaPlazo

        por_estado = dict(Incapacidad.objects.values_list("estado").annotate(total=Count("id")))
        alertas_abiertas = AlertaPlazo.objects.filter(atendida=False).count()
        return Response(
            {
                "total": Incapacidad.objects.count(),
                "por_estado": por_estado,
                "alertas_abiertas": alertas_abiertas,
                "en_revision": por_estado.get("EN_REVISION_INCONSISTENCIA", 0),
            }
        )

from rest_framework import serializers

from apps.incapacidades.models import Incapacidad

from .alerta import AlertaSerializer, AvisoSubsanacionSerializer
from .checklist import ChecklistSerializer
from .rehabilitacion import ConceptoRehabilitacionSerializer


class IncapacidadSerializer(serializers.ModelSerializer):
    colaborador_nombre = serializers.CharField(source="colaborador.nombre", read_only=True)
    colaborador_identificacion = serializers.CharField(
        source="colaborador.identificacion", read_only=True
    )
    entidad_nombre = serializers.CharField(source="entidad.nombre", read_only=True, default=None)
    checklist = ChecklistSerializer(read_only=True)
    avisos = AvisoSubsanacionSerializer(many=True, read_only=True)
    alertas = AlertaSerializer(many=True, read_only=True)
    concepto_rehabilitacion = ConceptoRehabilitacionSerializer(read_only=True)

    class Meta:
        model = Incapacidad
        fields = "__all__"
        read_only_fields = [
            "estado",
            "remision_tardia",
            "fecha_limite_transcripcion",
            "responsable_actual",
        ]


class IncapacidadCrearSerializer(serializers.Serializer):
    """Entrada de RF-001."""

    colaborador_id = serializers.IntegerField()
    tipo_caso = serializers.CharField()
    fecha_inicio = serializers.DateField()
    canal = serializers.CharField()
    fecha_fin = serializers.DateField(required=False, allow_null=True)
    fecha_expedicion = serializers.DateField(required=False, allow_null=True)
    fecha_remision = serializers.DateField(required=False, allow_null=True)

from rest_framework import serializers

from apps.incapacidades.models import Incapacidad


class IncapacidadSerializer(serializers.ModelSerializer):
    colaborador_nombre = serializers.CharField(source="colaborador.nombre", read_only=True)
    checklist = serializers.SerializerMethodField()

    class Meta:
        model = Incapacidad
        fields = "__all__"
        read_only_fields = [
            "estado",
            "remision_tardia",
            "fecha_limite_transcripcion",
            "responsable_actual",
        ]

    def get_checklist(self, obj):
        from .checklist import ChecklistSerializer

        checklist = getattr(obj, "checklist", None)
        return ChecklistSerializer(checklist).data if checklist else None


class IncapacidadCrearSerializer(serializers.Serializer):
    """Entrada de RF-001."""

    colaborador_id = serializers.IntegerField()
    tipo_caso = serializers.CharField()
    fecha_inicio = serializers.DateField()
    canal = serializers.CharField()
    fecha_fin = serializers.DateField(required=False, allow_null=True)
    fecha_expedicion = serializers.DateField(required=False, allow_null=True)
    fecha_remision = serializers.DateField(required=False, allow_null=True)

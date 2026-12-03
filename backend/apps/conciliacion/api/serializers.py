from rest_framework import serializers

from apps.conciliacion.models import ConciliacionContable


class ConciliacionContableSerializer(serializers.ModelSerializer):
    entidad_nombre = serializers.CharField(source="entidad.nombre", read_only=True, default=None)

    class Meta:
        model = ConciliacionContable
        fields = "__all__"

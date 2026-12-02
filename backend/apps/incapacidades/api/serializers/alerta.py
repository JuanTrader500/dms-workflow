from rest_framework import serializers

from apps.incapacidades.models import AlertaPlazo, AvisoSubsanacion


class AlertaSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertaPlazo
        fields = "__all__"


class AvisoSubsanacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AvisoSubsanacion
        fields = "__all__"

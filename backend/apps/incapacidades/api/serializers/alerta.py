from rest_framework import serializers

from apps.incapacidades.models import AlertaPlazo


class AlertaSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertaPlazo
        fields = "__all__"

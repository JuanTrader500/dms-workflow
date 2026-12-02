from rest_framework import serializers

from apps.incapacidades.models import ConceptoRehabilitacion


class ConceptoRehabilitacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConceptoRehabilitacion
        fields = "__all__"

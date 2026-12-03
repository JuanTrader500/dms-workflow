from rest_framework import serializers

from apps.incapacidades.models import ChecklistDocumental, ItemChecklist, ReglaDocumental


class ItemChecklistSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemChecklist
        fields = ["id", "tipo_requerido", "estado", "documento"]


class ChecklistSerializer(serializers.ModelSerializer):
    items = ItemChecklistSerializer(many=True, read_only=True)

    class Meta:
        model = ChecklistDocumental
        fields = ["id", "completo", "items"]


class ReglaDocumentalSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReglaDocumental
        fields = "__all__"

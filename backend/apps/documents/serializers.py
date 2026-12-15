from rest_framework import serializers

from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source="uploaded_by.full_name", read_only=True)

    class Meta:
        model = Document
        fields = (
            "id",
            "file_name",
            "mime_type",
            "file_size",
            "uploaded_by",
            "uploaded_by_name",
            "lead",
            "customer",
            "project",
            "task",
            "invoice",
            "employee",
            "created_at",
        )
        read_only_fields = ("id", "file_name", "mime_type", "file_size", "uploaded_by", "created_at")

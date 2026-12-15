from rest_framework import serializers

from .models import Contact


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = (
            "id",
            "customer",
            "first_name",
            "last_name",
            "email",
            "phone",
            "designation",
            "is_primary",
            "notes",
            "is_archived",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "is_archived", "created_at", "updated_at")

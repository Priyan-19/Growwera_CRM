from rest_framework import serializers

from .models import Lead, LeadConversion, LeadSource


class LeadSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadSource
        fields = ("id", "name", "is_active", "created_at")
        read_only_fields = ("id", "created_at")


class LeadConversionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadConversion
        fields = (
            "id",
            "lead",
            "customer",
            "converted_by",
            "notes",
            "lead_snapshot",
            "created_at",
        )
        read_only_fields = fields


class LeadSerializer(serializers.ModelSerializer):
    interested_service_ids = serializers.ListField(
        child=serializers.UUIDField(), write_only=True, required=False
    )
    conversion = LeadConversionSerializer(read_only=True)

    class Meta:
        model = Lead
        fields = (
            "id",
            "name",
            "company_name",
            "email",
            "phone",
            "website",
            "industry",
            "location",
            "source",
            "interested_services",
            "interested_service_ids",
            "expected_budget",
            "priority",
            "status",
            "assigned_to",
            "follow_up_date",
            "notes",
            "converted_customer",
            "conversion",
            "is_archived",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "interested_services",
            "converted_customer",
            "conversion",
            "is_archived",
            "created_at",
            "updated_at",
        )


class LeadConvertSerializer(serializers.Serializer):
    customer_id = serializers.UUIDField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, default="")

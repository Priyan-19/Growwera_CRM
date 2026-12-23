from rest_framework import serializers

from .models import AppRelease, CompanySettings, TaxRate


class CompanySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanySettings
        fields = (
            "id",
            "company_name",
            "legal_name",
            "tagline",
            "logo_url",
            "primary_color",
            "email",
            "phone",
            "website",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "postal_code",
            "country",
            "default_currency",
            "timezone",
            "gst_enabled",
            "gstin",
            "invoice_prefix",
            "next_invoice_number",
            "quotation_prefix",
            "next_quotation_number",
            "notification_preferences",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class TaxRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxRate
        fields = (
            "id",
            "name",
            "rate",
            "tax_type",
            "is_default",
            "is_active",
            "is_archived",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "is_archived", "created_at", "updated_at")


class AppReleaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppRelease
        fields = (
            "platform",
            "latest_version",
            "latest_build",
            "min_supported_build",
            "force_update",
            "download_url",
            "release_notes",
            "is_active",
            "updated_at",
        )
        read_only_fields = ("updated_at",)

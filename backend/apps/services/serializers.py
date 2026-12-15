from rest_framework import serializers

from .models import CustomerService, Service, ServiceCategory, ServiceSubscription


class ServiceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCategory
        fields = ("id", "name", "description", "is_active", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class ServiceSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Service
        fields = (
            "id",
            "category",
            "category_name",
            "name",
            "description",
            "default_price",
            "currency",
            "billing_type",
            "estimated_delivery_days",
            "deliverables",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class ServiceSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceSubscription
        fields = ("id", "billing_cycle", "next_billing_date", "auto_renew", "status", "cancelled_at")
        read_only_fields = fields


class CustomerServiceSerializer(serializers.ModelSerializer):
    subscription = ServiceSubscriptionSerializer(read_only=True)
    service_name_snapshot = serializers.CharField(required=False)
    agreed_price = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)

    class Meta:
        model = CustomerService
        fields = (
            "id",
            "customer",
            "service",
            "deal",
            "service_name_snapshot",
            "agreed_price",
            "currency",
            "billing_type",
            "status",
            "start_date",
            "end_date",
            "renewal_date",
            "notes",
            "subscription",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "subscription", "created_at", "updated_at")

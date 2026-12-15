from rest_framework import serializers

from .models import Customer, CustomerAddress


class CustomerAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerAddress
        fields = (
            "id",
            "customer",
            "address_type",
            "line1",
            "line2",
            "city",
            "state",
            "postal_code",
            "country",
            "is_primary",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "customer", "created_at", "updated_at")


class CustomerSerializer(serializers.ModelSerializer):
    addresses = CustomerAddressSerializer(many=True, read_only=True)

    class Meta:
        model = Customer
        fields = (
            "id",
            "name",
            "customer_type",
            "industry",
            "website",
            "email",
            "phone",
            "gstin",
            "status",
            "account_manager",
            "notes",
            "addresses",
            "is_archived",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "is_archived", "created_at", "updated_at")

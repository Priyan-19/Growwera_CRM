from decimal import Decimal
from rest_framework import serializers

from .models import Contract, Deal, Proposal, ProposalItem, Quotation, QuotationItem


class DealSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deal
        fields = (
            "id",
            "title",
            "lead",
            "customer",
            "stage",
            "expected_value",
            "currency",
            "probability",
            "expected_close_date",
            "assigned_to",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class QuotationItemInputSerializer(serializers.Serializer):
    service = serializers.UUIDField(required=False, allow_null=True)
    service_name_snapshot = serializers.CharField(max_length=200, required=False)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    quantity = serializers.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1.00"))
    unit_price = serializers.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = serializers.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_rate = serializers.UUIDField(required=False, allow_null=True)
    tax_rate_snapshot = serializers.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))


class QuotationItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuotationItem
        fields = (
            "id",
            "service",
            "service_name_snapshot",
            "description",
            "quantity",
            "unit_price",
            "discount_amount",
            "tax_rate",
            "tax_rate_snapshot",
            "tax_amount",
            "line_total",
        )


class QuotationSerializer(serializers.ModelSerializer):
    items = QuotationItemSerializer(many=True, read_only=True)
    items_input = QuotationItemInputSerializer(many=True, write_only=True)

    class Meta:
        model = Quotation
        fields = (
            "id",
            "quotation_number",
            "deal",
            "customer",
            "lead",
            "status",
            "currency",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "total_amount",
            "valid_until",
            "notes",
            "items",
            "items_input",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "quotation_number",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "total_amount",
            "items",
            "created_at",
            "updated_at",
        )


class ProposalItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProposalItem
        fields = (
            "id",
            "service",
            "service_name_snapshot",
            "description",
            "quantity",
            "unit_price",
            "discount_amount",
            "tax_rate_snapshot",
            "tax_amount",
            "line_total",
        )


class ProposalSerializer(serializers.ModelSerializer):
    items = ProposalItemSerializer(many=True, read_only=True)
    items_input = QuotationItemInputSerializer(many=True, write_only=True)

    class Meta:
        model = Proposal
        fields = (
            "id",
            "deal",
            "quotation",
            "version",
            "title",
            "summary",
            "status",
            "currency",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "total_amount",
            "accepted_at",
            "accepted_by_name",
            "rejection_reason",
            "items",
            "items_input",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "version",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "total_amount",
            "accepted_at",
            "accepted_by_name",
            "items",
            "created_at",
            "updated_at",
        )


class ProposalAcceptSerializer(serializers.Serializer):
    accepted_by_name = serializers.CharField(max_length=255, required=False, default="")
    create_contract = serializers.BooleanField(default=True)
    create_services = serializers.BooleanField(default=True)


class ProposalRejectSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class ContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contract
        fields = (
            "id",
            "contract_number",
            "deal",
            "customer",
            "proposal",
            "title",
            "value",
            "currency",
            "start_date",
            "end_date",
            "status",
            "terms",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

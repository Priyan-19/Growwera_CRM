from decimal import Decimal
from rest_framework import serializers

from .models import (
    CreditNote,
    Expense,
    ExpenseCategory,
    Invoice,
    InvoiceItem,
    Payment,
    PaymentAllocation,
    RecurringInvoice,
    Refund,
)


class InvoiceItemInputSerializer(serializers.Serializer):
    service = serializers.UUIDField(required=False, allow_null=True)
    description = serializers.CharField(max_length=255, required=False, allow_blank=True)
    quantity = serializers.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1.00"))
    unit_price = serializers.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = serializers.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_rate = serializers.UUIDField(required=False, allow_null=True)
    tax_rate_snapshot = serializers.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = (
            "id",
            "service",
            "description",
            "quantity",
            "unit_price",
            "discount_amount",
            "tax_rate_snapshot",
            "tax_amount",
            "line_total",
        )


class InvoiceSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    items = InvoiceItemSerializer(many=True, read_only=True)
    items_input = InvoiceItemInputSerializer(many=True, write_only=True)

    class Meta:
        model = Invoice
        fields = (
            "id",
            "invoice_number",
            "customer",
            "customer_name",
            "deal",
            "project",
            "milestone",
            "status",
            "issue_date",
            "due_date",
            "currency",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "total_amount",
            "amount_paid",
            "balance_due",
            "notes",
            "issued_at",
            "snapshot",
            "items",
            "items_input",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "invoice_number",
            "status",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "total_amount",
            "amount_paid",
            "balance_due",
            "issued_at",
            "snapshot",
            "items",
            "created_at",
            "updated_at",
        )


class PaymentAllocationSerializer(serializers.ModelSerializer):
    invoice_number = serializers.CharField(source="invoice.invoice_number", read_only=True)

    class Meta:
        model = PaymentAllocation
        fields = ("id", "payment", "invoice", "invoice_number", "amount", "notes", "created_at")
        read_only_fields = ("id", "payment", "created_at")


class PaymentAllocationInputSerializer(serializers.Serializer):
    invoice = serializers.UUIDField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    notes = serializers.CharField(required=False, allow_blank=True, default="")


class PaymentSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    allocations = PaymentAllocationSerializer(many=True, read_only=True)

    class Meta:
        model = Payment
        fields = (
            "id",
            "payment_number",
            "customer",
            "customer_name",
            "amount",
            "allocated_amount",
            "currency",
            "payment_date",
            "payment_method",
            "reference_number",
            "notes",
            "allocations",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "payment_number", "allocated_amount", "allocations", "created_at", "updated_at")


class ExpenseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseCategory
        fields = ("id", "name", "description", "created_at")
        read_only_fields = ("id", "created_at")


class ExpenseSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Expense
        fields = (
            "id",
            "category",
            "category_name",
            "project",
            "vendor_name",
            "description",
            "amount",
            "tax_amount",
            "currency",
            "expense_date",
            "status",
            "reference_number",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class CreditNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditNote
        fields = ("id", "credit_note_number", "invoice", "customer", "amount", "reason", "issued_date", "created_at")
        read_only_fields = ("id", "credit_note_number", "customer", "issued_date", "created_at")


class RefundSerializer(serializers.ModelSerializer):
    class Meta:
        model = Refund
        fields = ("id", "refund_number", "payment", "customer", "amount", "refund_date", "reason", "reference_number", "created_at")
        read_only_fields = ("id", "refund_number", "customer", "refund_date", "created_at")


class RecurringInvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecurringInvoice
        fields = ("id", "customer", "customer_service", "title", "frequency", "next_run_date", "amount", "currency", "is_active", "created_at")
        read_only_fields = ("id", "created_at")

from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from apps.customers.models import Customer
from apps.projects.models import Project, ProjectMilestone
from apps.sales.models import Deal
from apps.services.models import CustomerService, Service
from common.models import ArchivableModel, TimeStampedUUIDModel


class InvoiceStatusChoices(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    ISSUED = "ISSUED", "Issued"
    PARTIALLY_PAID = "PARTIALLY_PAID", "Partially Paid"
    PAID = "PAID", "Paid"
    OVERDUE = "OVERDUE", "Overdue"
    CANCELLED = "CANCELLED", "Cancelled"


class Invoice(ArchivableModel):
    invoice_number = models.CharField(max_length=40, unique=True, db_index=True)
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="invoices"
    )
    deal = models.ForeignKey(
        Deal, null=True, blank=True, on_delete=models.SET_NULL, related_name="invoices"
    )
    project = models.ForeignKey(
        Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="invoices"
    )
    milestone = models.ForeignKey(
        ProjectMilestone, null=True, blank=True, on_delete=models.SET_NULL, related_name="invoices"
    )
    status = models.CharField(
        max_length=20,
        choices=InvoiceStatusChoices.choices,
        default=InvoiceStatusChoices.DRAFT,
        db_index=True,
    )
    issue_date = models.DateField(null=True, blank=True, db_index=True)
    due_date = models.DateField(null=True, blank=True, db_index=True)
    currency = models.CharField(max_length=10, default="INR")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    balance_due = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    notes = models.TextField(blank=True, default="")
    issued_at = models.DateTimeField(null=True, blank=True)
    snapshot = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "invoices"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                check=Q(total_amount__gte=0) & Q(amount_paid__gte=0) & Q(balance_due__gte=0),
                name="invoice_non_negative_amounts",
            )
        ]

    def __str__(self) -> str:
        return self.invoice_number


class InvoiceItem(TimeStampedUUIDModel):
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="items"
    )
    service = models.ForeignKey(
        Service, null=True, blank=True, on_delete=models.SET_NULL, related_name="invoice_items"
    )
    description = models.CharField(max_length=255)
    quantity = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("1.00"), validators=[MinValueValidator(Decimal("0.01"))]
    )
    unit_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )
    discount_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))]
    )
    tax_rate_snapshot = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("0.00")
    )
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "invoiceitems"


class PaymentMethodChoices(models.TextChoices):
    BANK_TRANSFER = "BANK_TRANSFER", "Bank Transfer"
    UPI = "UPI", "UPI"
    CARD = "CARD", "Card"
    CASH = "CASH", "Cash"
    CHEQUE = "CHEQUE", "Cheque"
    OTHER = "OTHER", "Other"


class Payment(ArchivableModel):
    payment_number = models.CharField(max_length=40, unique=True, db_index=True)
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="payments"
    )
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    allocated_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    currency = models.CharField(max_length=10, default="INR")
    payment_date = models.DateField(db_index=True)
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethodChoices.choices,
        default=PaymentMethodChoices.BANK_TRANSFER,
    )
    reference_number = models.CharField(max_length=120, blank=True, default="")
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "payments"
        ordering = ["-payment_date", "-created_at"]
        constraints = [
            models.CheckConstraint(
                check=Q(amount__gt=0) & Q(allocated_amount__gte=0),
                name="payment_valid_amounts",
            )
        ]


class PaymentAllocation(TimeStampedUUIDModel):
    payment = models.ForeignKey(
        Payment, on_delete=models.PROTECT, related_name="allocations"
    )
    invoice = models.ForeignKey(
        Invoice, on_delete=models.PROTECT, related_name="payment_allocations"
    )
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "paymentallocations"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                check=Q(amount__gt=0),
                name="payment_allocation_amount_gt_0",
            )
        ]


class ExpenseCategory(ArchivableModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "expensecategories"
        ordering = ["name"]


class ExpenseStatusChoices(models.TextChoices):
    RECORDED = "RECORDED", "Recorded"
    APPROVED = "APPROVED", "Approved"
    REIMBURSED = "REIMBURSED", "Reimbursed"


class Expense(ArchivableModel):
    category = models.ForeignKey(
        ExpenseCategory, on_delete=models.PROTECT, related_name="expenses"
    )
    project = models.ForeignKey(
        Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="expenses"
    )
    vendor_name = models.CharField(max_length=200, blank=True, default="")
    description = models.CharField(max_length=255)
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    tax_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))]
    )
    currency = models.CharField(max_length=10, default="INR")
    expense_date = models.DateField(db_index=True)
    status = models.CharField(
        max_length=20,
        choices=ExpenseStatusChoices.choices,
        default=ExpenseStatusChoices.RECORDED,
        db_index=True,
    )
    reference_number = models.CharField(max_length=120, blank=True, default="")

    class Meta:
        db_table = "expenses"
        ordering = ["-expense_date", "-created_at"]


class CreditNote(ArchivableModel):
    credit_note_number = models.CharField(max_length=40, unique=True)
    invoice = models.ForeignKey(
        Invoice, on_delete=models.PROTECT, related_name="credit_notes"
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="credit_notes"
    )
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    reason = models.TextField()
    issued_date = models.DateField()

    class Meta:
        db_table = "creditnotes"
        ordering = ["-issued_date"]


class Refund(ArchivableModel):
    refund_number = models.CharField(max_length=40, unique=True)
    payment = models.ForeignKey(
        Payment, on_delete=models.PROTECT, related_name="refunds"
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="refunds"
    )
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    refund_date = models.DateField()
    reason = models.TextField()
    reference_number = models.CharField(max_length=120, blank=True, default="")

    class Meta:
        db_table = "refunds"
        ordering = ["-refund_date"]


class RecurringInvoice(ArchivableModel):
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="recurring_invoices"
    )
    customer_service = models.ForeignKey(
        CustomerService, null=True, blank=True, on_delete=models.SET_NULL, related_name="recurring_invoices"
    )
    title = models.CharField(max_length=200)
    frequency = models.CharField(max_length=20, default="MONTHLY")
    next_run_date = models.DateField(db_index=True)
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    currency = models.CharField(max_length=10, default="INR")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "recurringinvoices"
        ordering = ["next_run_date"]

from decimal import Decimal
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.company.models import TaxRate
from apps.customers.models import Customer
from apps.leads.models import Lead
from apps.services.models import Service
from common.models import ArchivableModel, TimeStampedUUIDModel


class DealStageChoices(models.TextChoices):
    QUALIFICATION = "QUALIFICATION", "Qualification"
    PROPOSAL = "PROPOSAL", "Proposal"
    NEGOTIATION = "NEGOTIATION", "Negotiation"
    WON = "WON", "Won"
    LOST = "LOST", "Lost"


class Deal(ArchivableModel):
    title = models.CharField(max_length=255, db_index=True)
    lead = models.ForeignKey(
        Lead, null=True, blank=True, on_delete=models.SET_NULL, related_name="deals"
    )
    customer = models.ForeignKey(
        Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name="deals"
    )
    stage = models.CharField(
        max_length=20,
        choices=DealStageChoices.choices,
        default=DealStageChoices.QUALIFICATION,
        db_index=True,
    )
    expected_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(0)],
    )
    currency = models.CharField(max_length=10, default="INR")
    probability = models.PositiveSmallIntegerField(
        default=25, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    expected_close_date = models.DateField(null=True, blank=True)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_deals",
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "deals"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.stage})"


class QuotationStatusChoices(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    SENT = "SENT", "Sent"
    ACCEPTED = "ACCEPTED", "Accepted"
    REJECTED = "REJECTED", "Rejected"
    EXPIRED = "EXPIRED", "Expired"


class Quotation(ArchivableModel):
    quotation_number = models.CharField(max_length=40, unique=True, db_index=True)
    deal = models.ForeignKey(Deal, on_delete=models.PROTECT, related_name="quotations")
    customer = models.ForeignKey(
        Customer, null=True, blank=True, on_delete=models.PROTECT, related_name="quotations"
    )
    lead = models.ForeignKey(
        Lead, null=True, blank=True, on_delete=models.SET_NULL, related_name="quotations"
    )
    status = models.CharField(
        max_length=20,
        choices=QuotationStatusChoices.choices,
        default=QuotationStatusChoices.DRAFT,
        db_index=True,
    )
    currency = models.CharField(max_length=10, default="INR")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    valid_until = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "quotations"
        ordering = ["-created_at"]


class QuotationItem(TimeStampedUUIDModel):
    quotation = models.ForeignKey(
        Quotation, on_delete=models.CASCADE, related_name="items"
    )
    service = models.ForeignKey(
        Service, null=True, blank=True, on_delete=models.SET_NULL, related_name="quotation_items"
    )
    service_name_snapshot = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    quantity = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("1.00"), validators=[MinValueValidator(0.01)]
    )
    unit_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    discount_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(0)]
    )
    tax_rate = models.ForeignKey(
        TaxRate, null=True, blank=True, on_delete=models.SET_NULL, related_name="quotation_items"
    )
    tax_rate_snapshot = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("0.00")
    )
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "quotationitems"


class ProposalStatusChoices(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    SENT = "SENT", "Sent"
    ACCEPTED = "ACCEPTED", "Accepted"
    REJECTED = "REJECTED", "Rejected"
    SUPERSEDED = "SUPERSEDED", "Superseded"


class Proposal(ArchivableModel):
    deal = models.ForeignKey(Deal, on_delete=models.PROTECT, related_name="proposals")
    quotation = models.ForeignKey(
        Quotation, null=True, blank=True, on_delete=models.SET_NULL, related_name="proposals"
    )
    version = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=255)
    summary = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=ProposalStatusChoices.choices,
        default=ProposalStatusChoices.DRAFT,
        db_index=True,
    )
    currency = models.CharField(max_length=10, default="INR")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    accepted_at = models.DateTimeField(null=True, blank=True)
    accepted_by_name = models.CharField(max_length=255, blank=True, default="")
    rejection_reason = models.TextField(blank=True, default="")

    class Meta:
        db_table = "proposals"
        unique_together = ("deal", "version")
        ordering = ["-version", "-created_at"]


class ProposalItem(TimeStampedUUIDModel):
    proposal = models.ForeignKey(
        Proposal, on_delete=models.CASCADE, related_name="items"
    )
    service = models.ForeignKey(
        Service, null=True, blank=True, on_delete=models.SET_NULL, related_name="proposal_items"
    )
    service_name_snapshot = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    quantity = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("1.00"), validators=[MinValueValidator(0.01)]
    )
    unit_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    discount_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(0)]
    )
    tax_rate_snapshot = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("0.00")
    )
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "proposalitems"


class ContractStatusChoices(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    ACTIVE = "ACTIVE", "Active"
    COMPLETED = "COMPLETED", "Completed"
    TERMINATED = "TERMINATED", "Terminated"


class Contract(ArchivableModel):
    contract_number = models.CharField(max_length=40, unique=True, db_index=True)
    deal = models.OneToOneField(
        Deal, null=True, blank=True, on_delete=models.PROTECT, related_name="contract"
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="contracts"
    )
    proposal = models.ForeignKey(
        Proposal, null=True, blank=True, on_delete=models.SET_NULL, related_name="contracts"
    )
    title = models.CharField(max_length=255)
    value = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=10, default="INR")
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=ContractStatusChoices.choices,
        default=ContractStatusChoices.DRAFT,
        db_index=True,
    )
    terms = models.TextField(blank=True, default="")

    class Meta:
        db_table = "contracts"
        ordering = ["-created_at"]

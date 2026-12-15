from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.customers.models import Customer
from apps.services.models import Service
from common.models import ArchivableModel, TimeStampedUUIDModel


class LeadPriorityChoices(models.TextChoices):
    LOW = "LOW", "Low"
    MEDIUM = "MEDIUM", "Medium"
    HIGH = "HIGH", "High"
    URGENT = "URGENT", "Urgent"


class LeadStatusChoices(models.TextChoices):
    NEW = "NEW", "New"
    CONTACTED = "CONTACTED", "Contacted"
    QUALIFIED = "QUALIFIED", "Qualified"
    PROPOSAL_SENT = "PROPOSAL_SENT", "Proposal Sent"
    NEGOTIATION = "NEGOTIATION", "Negotiation"
    WON = "WON", "Won"
    LOST = "LOST", "Lost"


class LeadSource(TimeStampedUUIDModel):
    name = models.CharField(max_length=120, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "leadsources"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Lead(ArchivableModel):
    name = models.CharField(max_length=255, db_index=True)
    company_name = models.CharField(max_length=255, blank=True, default="", db_index=True)
    email = models.EmailField(blank=True, default="", db_index=True)
    phone = models.CharField(max_length=40, blank=True, default="", db_index=True)
    website = models.URLField(blank=True, default="")
    industry = models.CharField(max_length=120, blank=True, default="")
    location = models.CharField(max_length=120, blank=True, default="")
    source = models.ForeignKey(
        LeadSource, null=True, blank=True, on_delete=models.SET_NULL, related_name="leads"
    )
    interested_services = models.ManyToManyField(
        Service, through="LeadService", related_name="interested_leads"
    )
    expected_budget = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )
    priority = models.CharField(
        max_length=20,
        choices=LeadPriorityChoices.choices,
        default=LeadPriorityChoices.MEDIUM,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=LeadStatusChoices.choices,
        default=LeadStatusChoices.NEW,
        db_index=True,
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_leads",
    )
    follow_up_date = models.DateField(null=True, blank=True, db_index=True)
    notes = models.TextField(blank=True, default="")
    converted_customer = models.ForeignKey(
        Customer,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="converted_from_leads",
    )

    class Meta:
        db_table = "leads"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.status})"


class LeadService(TimeStampedUUIDModel):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)

    class Meta:
        db_table = "leadservices"
        unique_together = ("lead", "service")


class LeadConversion(TimeStampedUUIDModel):
    lead = models.OneToOneField(
        Lead, on_delete=models.PROTECT, related_name="conversion"
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="lead_conversions"
    )
    converted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="lead_conversions"
    )
    notes = models.TextField(blank=True, default="")
    lead_snapshot = models.JSONField(default=dict)

    class Meta:
        db_table = "leadconversions"
        ordering = ["-created_at"]

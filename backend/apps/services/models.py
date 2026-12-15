from django.core.validators import MinValueValidator
from django.db import models

from apps.customers.models import Customer
from common.models import ArchivableModel, TimeStampedUUIDModel


class BillingTypeChoices(models.TextChoices):
    ONE_TIME = "ONE_TIME", "One-time"
    MONTHLY = "MONTHLY", "Monthly"
    QUARTERLY = "QUARTERLY", "Quarterly"
    ANNUAL = "ANNUAL", "Annual"
    CUSTOM = "CUSTOM", "Custom"


class ServiceCategory(ArchivableModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "servicecategories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Service(ArchivableModel):
    category = models.ForeignKey(
        ServiceCategory, on_delete=models.PROTECT, related_name="services"
    )
    name = models.CharField(max_length=200, db_index=True)
    description = models.TextField(blank=True, default="")
    default_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=10, default="INR")
    billing_type = models.CharField(
        max_length=20,
        choices=BillingTypeChoices.choices,
        default=BillingTypeChoices.ONE_TIME,
    )
    estimated_delivery_days = models.PositiveIntegerField(null=True, blank=True)
    deliverables = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "services"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class CustomerServiceStatusChoices(models.TextChoices):
    PENDING = "PENDING", "Pending"
    ACTIVE = "ACTIVE", "Active"
    PAUSED = "PAUSED", "Paused"
    CANCELLED = "CANCELLED", "Cancelled"
    COMPLETED = "COMPLETED", "Completed"


class CustomerService(ArchivableModel):
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="customer_services"
    )
    service = models.ForeignKey(
        Service, on_delete=models.PROTECT, related_name="customer_services"
    )
    deal = models.ForeignKey(
        "sales.Deal",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="customer_services",
    )
    service_name_snapshot = models.CharField(max_length=200)
    agreed_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=10, default="INR")
    billing_type = models.CharField(
        max_length=20,
        choices=BillingTypeChoices.choices,
        default=BillingTypeChoices.ONE_TIME,
    )
    status = models.CharField(
        max_length=20,
        choices=CustomerServiceStatusChoices.choices,
        default=CustomerServiceStatusChoices.PENDING,
        db_index=True,
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    renewal_date = models.DateField(null=True, blank=True, db_index=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "customerservices"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.customer.name} — {self.service_name_snapshot}"


class SubscriptionStatusChoices(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    PAUSED = "PAUSED", "Paused"
    CANCELLED = "CANCELLED", "Cancelled"


class ServiceSubscription(TimeStampedUUIDModel):
    customer_service = models.OneToOneField(
        CustomerService, on_delete=models.CASCADE, related_name="subscription"
    )
    billing_cycle = models.CharField(
        max_length=20,
        choices=BillingTypeChoices.choices,
        default=BillingTypeChoices.MONTHLY,
    )
    next_billing_date = models.DateField(null=True, blank=True, db_index=True)
    auto_renew = models.BooleanField(default=True)
    status = models.CharField(
        max_length=20,
        choices=SubscriptionStatusChoices.choices,
        default=SubscriptionStatusChoices.ACTIVE,
        db_index=True,
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "servicesubscriptions"

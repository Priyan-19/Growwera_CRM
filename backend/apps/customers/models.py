from django.conf import settings
from django.db import models

from common.models import ArchivableModel, TimeStampedUUIDModel


class CustomerTypeChoices(models.TextChoices):
    COMPANY = "COMPANY", "Company"
    INDIVIDUAL = "INDIVIDUAL", "Individual"


class CustomerStatusChoices(models.TextChoices):
    PROSPECT = "PROSPECT", "Prospect"
    ACTIVE = "ACTIVE", "Active"
    INACTIVE = "INACTIVE", "Inactive"


class Customer(ArchivableModel):
    name = models.CharField(max_length=255, db_index=True)
    customer_type = models.CharField(
        max_length=20,
        choices=CustomerTypeChoices.choices,
        default=CustomerTypeChoices.COMPANY,
    )
    industry = models.CharField(max_length=120, blank=True, default="")
    website = models.URLField(blank=True, default="")
    email = models.EmailField(blank=True, default="", db_index=True)
    phone = models.CharField(max_length=40, blank=True, default="")
    gstin = models.CharField(max_length=32, blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=CustomerStatusChoices.choices,
        default=CustomerStatusChoices.ACTIVE,
        db_index=True,
    )
    account_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="managed_customers",
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "customers"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name


class AddressTypeChoices(models.TextChoices):
    BILLING = "BILLING", "Billing"
    SHIPPING = "SHIPPING", "Shipping"
    OFFICE = "OFFICE", "Office"


class CustomerAddress(TimeStampedUUIDModel):
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="addresses"
    )
    address_type = models.CharField(
        max_length=20,
        choices=AddressTypeChoices.choices,
        default=AddressTypeChoices.BILLING,
    )
    line1 = models.CharField(max_length=255)
    line2 = models.CharField(max_length=255, blank=True, default="")
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    country = models.CharField(max_length=100, default="India")
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = "customeraddresses"
        ordering = ["-is_primary", "-created_at"]

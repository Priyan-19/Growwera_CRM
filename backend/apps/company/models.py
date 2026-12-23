from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from common.models import ArchivableModel, TimeStampedUUIDModel


class CompanySettings(TimeStampedUUIDModel):
    company_name = models.CharField(max_length=255, blank=True, default="")
    legal_name = models.CharField(max_length=255, blank=True, default="")
    tagline = models.CharField(max_length=255, blank=True, default="")
    logo_url = models.URLField(blank=True, default="")
    primary_color = models.CharField(max_length=20, default="#0F172A")
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=40, blank=True, default="")
    website = models.URLField(blank=True, default="")
    address_line1 = models.CharField(max_length=255, blank=True, default="")
    address_line2 = models.CharField(max_length=255, blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    state = models.CharField(max_length=100, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    country = models.CharField(max_length=100, default="India")
    default_currency = models.CharField(max_length=10, default="INR")
    timezone = models.CharField(max_length=64, default="Asia/Kolkata")
    gst_enabled = models.BooleanField(default=True)
    gstin = models.CharField(max_length=32, blank=True, default="")
    invoice_prefix = models.CharField(max_length=20, default="INV-")
    next_invoice_number = models.PositiveIntegerField(default=1)
    quotation_prefix = models.CharField(max_length=20, default="QT-")
    next_quotation_number = models.PositiveIntegerField(default=1)
    notification_preferences = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "companysettings"

    def __str__(self) -> str:
        return self.company_name or "Company Settings"


class TaxTypeChoices(models.TextChoices):
    GST = "GST", "GST"
    CGST = "CGST", "CGST"
    SGST = "SGST", "SGST"
    IGST = "IGST", "IGST"
    CUSTOM = "CUSTOM", "Custom"


class TaxRate(ArchivableModel):
    name = models.CharField(max_length=100, unique=True)
    rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    tax_type = models.CharField(
        max_length=20,
        choices=TaxTypeChoices.choices,
        default=TaxTypeChoices.GST,
    )
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "taxrates"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.rate}%)"


class AppPlatformChoices(models.TextChoices):
    ANDROID = "android", "Android"
    IOS = "ios", "iOS"


class AppRelease(TimeStampedUUIDModel):
    platform = models.CharField(
        max_length=20,
        choices=AppPlatformChoices.choices,
        default=AppPlatformChoices.ANDROID,
        unique=True,
    )
    latest_version = models.CharField(max_length=32, default="1.0.0")
    latest_build = models.PositiveIntegerField(default=1)
    min_supported_build = models.PositiveIntegerField(default=1)
    force_update = models.BooleanField(default=False)
    download_url = models.URLField(blank=True, default="")
    release_notes = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "appreleases"
        ordering = ["platform"]

    def __str__(self) -> str:
        return f"{self.platform} v{self.latest_version} ({self.latest_build})"

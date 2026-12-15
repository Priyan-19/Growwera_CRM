from django.db import transaction

from apps.audit.services import AuditService

from .models import CompanySettings, TaxRate


class CompanyService:
    @staticmethod
    def get_settings() -> CompanySettings:
        obj = CompanySettings.objects.first()
        if obj is None:
            obj = CompanySettings.objects.create()
        return obj

    @staticmethod
    @transaction.atomic
    def update_settings(*, actor=None, request=None, **fields) -> CompanySettings:
        obj = CompanyService.get_settings()
        changes = {}
        for key, value in fields.items():
            if hasattr(obj, key) and getattr(obj, key) != value:
                changes[key] = {"from": getattr(obj, key), "to": value}
                setattr(obj, key, value)
        if changes:
            obj.save()
            AuditService.record(
                action="COMPANY_SETTINGS_UPDATED",
                entity_type="CompanySettings",
                entity_id=str(obj.id),
                actor=actor,
                changes=changes,
                request=request,
            )
        return obj

    @staticmethod
    @transaction.atomic
    def create_tax_rate(*, actor=None, request=None, **data) -> TaxRate:
        if data.get("is_default"):
            TaxRate.objects.filter(is_default=True).update(is_default=False)
        tax_rate = TaxRate.objects.create(**data)
        AuditService.record(
            action="TAX_RATE_CREATED",
            entity_type="TaxRate",
            entity_id=str(tax_rate.id),
            actor=actor,
            changes={"name": tax_rate.name, "rate": str(tax_rate.rate)},
            request=request,
        )
        return tax_rate

    @staticmethod
    @transaction.atomic
    def update_tax_rate(tax_rate: TaxRate, *, actor=None, request=None, **data) -> TaxRate:
        if data.get("is_default"):
            TaxRate.objects.exclude(pk=tax_rate.pk).filter(is_default=True).update(is_default=False)
        for key, value in data.items():
            setattr(tax_rate, key, value)
        tax_rate.save()
        AuditService.record(
            action="TAX_RATE_UPDATED",
            entity_type="TaxRate",
            entity_id=str(tax_rate.id),
            actor=actor,
            changes={"name": tax_rate.name, "rate": str(tax_rate.rate)},
            request=request,
        )
        return tax_rate

    @staticmethod
    @transaction.atomic
    def archive_tax_rate(tax_rate: TaxRate, *, actor=None, request=None) -> None:
        tax_rate.is_active = False
        tax_rate.is_default = False
        tax_rate.save(update_fields=["is_active", "is_default", "updated_at"])
        tax_rate.archive()
        AuditService.record(
            action="TAX_RATE_ARCHIVED",
            entity_type="TaxRate",
            entity_id=str(tax_rate.id),
            actor=actor,
            changes={"name": tax_rate.name},
            request=request,
        )

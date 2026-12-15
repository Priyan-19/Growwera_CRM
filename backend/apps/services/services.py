from django.db import transaction
from django.utils import timezone

from apps.audit.services import AuditService

from .models import (
    BillingTypeChoices,
    CustomerService,
    CustomerServiceStatusChoices,
    Service,
    ServiceCategory,
    ServiceSubscription,
    SubscriptionStatusChoices,
)


class ServiceCatalogService:
    @staticmethod
    @transaction.atomic
    def create_customer_service(*, actor=None, request=None, **data) -> CustomerService:
        service: Service = data["service"]
        data.setdefault("service_name_snapshot", service.name)
        data.setdefault("agreed_price", service.default_price)
        data.setdefault("currency", service.currency)
        data.setdefault("billing_type", service.billing_type)
        cs = CustomerService.objects.create(**data)
        if cs.billing_type != BillingTypeChoices.ONE_TIME:
            ServiceSubscription.objects.create(
                customer_service=cs,
                billing_cycle=cs.billing_type,
                next_billing_date=cs.renewal_date or cs.start_date,
                status=SubscriptionStatusChoices.ACTIVE
                if cs.status == CustomerServiceStatusChoices.ACTIVE
                else SubscriptionStatusChoices.PAUSED,
            )
        AuditService.record(
            action="CUSTOMER_SERVICE_CREATED",
            entity_type="CustomerService",
            entity_id=str(cs.id),
            actor=actor,
            changes={"customer_id": str(cs.customer_id), "service": cs.service_name_snapshot},
            request=request,
        )
        return cs

    @staticmethod
    @transaction.atomic
    def activate_customer_service(cs: CustomerService, *, actor=None, request=None) -> CustomerService:
        cs.status = CustomerServiceStatusChoices.ACTIVE
        if not cs.start_date:
            cs.start_date = timezone.localdate()
        cs.save(update_fields=["status", "start_date", "updated_at"])
        if hasattr(cs, "subscription"):
            cs.subscription.status = SubscriptionStatusChoices.ACTIVE
            cs.subscription.save(update_fields=["status", "updated_at"])
        AuditService.record(
            action="CUSTOMER_SERVICE_ACTIVATED",
            entity_type="CustomerService",
            entity_id=str(cs.id),
            actor=actor,
            request=request,
        )
        return cs

    @staticmethod
    @transaction.atomic
    def cancel_customer_service(cs: CustomerService, *, actor=None, request=None) -> CustomerService:
        cs.status = CustomerServiceStatusChoices.CANCELLED
        cs.end_date = cs.end_date or timezone.localdate()
        cs.save(update_fields=["status", "end_date", "updated_at"])
        if hasattr(cs, "subscription"):
            cs.subscription.status = SubscriptionStatusChoices.CANCELLED
            cs.subscription.cancelled_at = timezone.now()
            cs.subscription.auto_renew = False
            cs.subscription.save(update_fields=["status", "cancelled_at", "auto_renew", "updated_at"])
        AuditService.record(
            action="CUSTOMER_SERVICE_CANCELLED",
            entity_type="CustomerService",
            entity_id=str(cs.id),
            actor=actor,
            request=request,
        )
        return cs

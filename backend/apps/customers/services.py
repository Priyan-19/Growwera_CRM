from django.db import transaction

from apps.audit.services import AuditService

from .models import Customer, CustomerAddress


class CustomerMgmtService:
    @staticmethod
    @transaction.atomic
    def create_customer(*, actor=None, request=None, **data) -> Customer:
        customer = Customer.objects.create(**data)
        AuditService.record(
            action="CUSTOMER_CREATED",
            entity_type="Customer",
            entity_id=str(customer.id),
            actor=actor,
            changes={"name": customer.name},
            request=request,
        )
        return customer

    @staticmethod
    @transaction.atomic
    def update_customer(customer: Customer, *, actor=None, request=None, **data) -> Customer:
        for k, v in data.items():
            setattr(customer, k, v)
        customer.save()
        AuditService.record(
            action="CUSTOMER_UPDATED",
            entity_type="Customer",
            entity_id=str(customer.id),
            actor=actor,
            changes={"name": customer.name, "status": customer.status},
            request=request,
        )
        return customer

    @staticmethod
    @transaction.atomic
    def archive_customer(customer: Customer, *, actor=None, request=None) -> None:
        customer.archive()
        AuditService.record(
            action="CUSTOMER_ARCHIVED",
            entity_type="Customer",
            entity_id=str(customer.id),
            actor=actor,
            changes={"name": customer.name},
            request=request,
        )

    @staticmethod
    @transaction.atomic
    def add_address(customer: Customer, **data) -> CustomerAddress:
        if data.get("is_primary"):
            CustomerAddress.objects.filter(customer=customer, is_primary=True).update(
                is_primary=False
            )
        return CustomerAddress.objects.create(customer=customer, **data)

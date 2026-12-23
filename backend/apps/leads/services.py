from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q

from apps.audit.services import AuditService
from apps.contacts.models import Contact
from apps.customers.models import Customer
from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService
from apps.sales.models import Deal, Quotation

from .models import Lead, LeadConversion, LeadService, LeadStatusChoices


class LeadManagementService:
    @staticmethod
    def find_duplicates(*, email: str = "", phone: str = "", exclude_id=None):
        query = Q()
        if email:
            query |= Q(email__iexact=email.strip())
        if phone:
            query |= Q(phone__iexact=phone.strip())
        if not query:
            return Lead.objects.none()
        qs = Lead.objects.filter(is_archived=False).filter(query)
        if exclude_id:
            qs = qs.exclude(pk=exclude_id)
        return qs

    @staticmethod
    @transaction.atomic
    def create_lead(*, interested_service_ids=None, actor=None, request=None, **data) -> Lead:
        lead = Lead.objects.create(**data)
        if interested_service_ids:
            LeadService.objects.bulk_create(
                [LeadService(lead=lead, service_id=sid) for sid in interested_service_ids]
            )
        AuditService.record(
            action="LEAD_CREATED",
            entity_type="Lead",
            entity_id=str(lead.id),
            actor=actor,
            changes={"name": lead.name, "status": lead.status},
            request=request,
        )
        if lead.assigned_to:
            NotificationService.notify(
                lead.assigned_to,
                title=f"New lead assigned: {lead.name}",
                message=f"You have been assigned lead {lead.name} ({lead.company_name or 'Individual'}).",
                notification_type=NotificationTypeChoices.LEAD_ASSIGNED,
                related_entity_type="Lead",
                related_entity_id=str(lead.id),
                actor=actor,
            )
        return lead

    @staticmethod
    @transaction.atomic
    def update_lead(lead: Lead, *, interested_service_ids=None, actor=None, request=None, **data) -> Lead:
        prev_assigned_id = lead.assigned_to_id
        for k, v in data.items():
            setattr(lead, k, v)
        lead.save()
        if interested_service_ids is not None:
            LeadService.objects.filter(lead=lead).delete()
            LeadService.objects.bulk_create(
                [LeadService(lead=lead, service_id=sid) for sid in interested_service_ids]
            )
        AuditService.record(
            action="LEAD_UPDATED",
            entity_type="Lead",
            entity_id=str(lead.id),
            actor=actor,
            changes={"status": lead.status},
            request=request,
        )
        if lead.assigned_to and lead.assigned_to_id != prev_assigned_id:
            NotificationService.notify(
                lead.assigned_to,
                title=f"Lead assigned to you: {lead.name}",
                message=f"Lead {lead.name} has been assigned to you.",
                notification_type=NotificationTypeChoices.LEAD_ASSIGNED,
                related_entity_type="Lead",
                related_entity_id=str(lead.id),
                actor=actor,
            )
        return lead

    @staticmethod
    @transaction.atomic
    def convert_lead(
        lead_id,
        *,
        actor,
        customer_id=None,
        notes: str = "",
        request=None,
    ) -> LeadConversion:
        lead = Lead.objects.select_for_update().get(pk=lead_id, is_archived=False)

        if hasattr(lead, "conversion"):
            raise ValidationError("Lead has already been converted.")
        if lead.status == LeadStatusChoices.LOST:
            raise ValidationError("Cannot convert a LOST lead. Reopen it first.")

        if customer_id:
            customer = Customer.objects.get(pk=customer_id, is_archived=False)
        else:
            customer = Customer.objects.create(
                name=lead.company_name or lead.name,
                customer_type="COMPANY" if lead.company_name else "INDIVIDUAL",
                industry=lead.industry,
                website=lead.website,
                email=lead.email,
                phone=lead.phone,
                notes=lead.notes,
            )
            name_parts = lead.name.strip().split(" ", 1)
            Contact.objects.create(
                customer=customer,
                first_name=name_parts[0],
                last_name=name_parts[1] if len(name_parts) > 1 else "",
                email=lead.email,
                phone=lead.phone,
                is_primary=True,
            )

        lead.converted_customer = customer
        lead.status = LeadStatusChoices.WON
        lead.save(update_fields=["converted_customer", "status", "updated_at"])

        # Connect existing deals and quotations from this lead to the customer
        Deal.objects.filter(lead=lead, customer__isnull=True).update(customer=customer)
        Quotation.objects.filter(lead=lead, customer__isnull=True).update(customer=customer)

        snapshot = {
            "name": lead.name,
            "company_name": lead.company_name,
            "email": lead.email,
            "phone": lead.phone,
            "source": lead.source.name if lead.source else None,
            "expected_budget": str(lead.expected_budget) if lead.expected_budget is not None else None,
        }
        conversion = LeadConversion.objects.create(
            lead=lead,
            customer=customer,
            converted_by=actor,
            notes=notes,
            lead_snapshot=snapshot,
        )
        AuditService.record(
            action="LEAD_CONVERTED",
            entity_type="Lead",
            entity_id=str(lead.id),
            actor=actor,
            changes={"customer_id": str(customer.id), "conversion_id": str(conversion.id)},
            request=request,
        )
        NotificationService.notify_roles(
            title=f"Lead converted: {lead.name}",
            message=f"Lead {lead.name} was converted to customer {customer.name}.",
            notification_type=NotificationTypeChoices.LEAD_CONVERTED,
            related_entity_type="Lead",
            related_entity_id=str(lead.id),
            actor=actor,
        )
        if lead.assigned_to:
            NotificationService.notify(
                lead.assigned_to,
                title=f"Lead converted: {lead.name}",
                message=f"Your lead {lead.name} has been converted to customer {customer.name}.",
                notification_type=NotificationTypeChoices.LEAD_CONVERTED,
                related_entity_type="Lead",
                related_entity_id=str(lead.id),
                actor=actor,
            )
        return conversion

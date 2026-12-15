from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.services import AuditService
from apps.company.models import CompanySettings, TaxRate
from apps.services.models import CustomerService, Service

from .models import (
    Contract,
    ContractStatusChoices,
    Deal,
    DealStageChoices,
    Proposal,
    ProposalItem,
    ProposalStatusChoices,
    Quotation,
    QuotationItem,
)

TWO_PLACES = Decimal("0.01")


def _money(val: Decimal) -> Decimal:
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _compute_line(item_data: dict) -> dict:
    qty = Decimal(item_data.get("quantity", Decimal("1.00")))
    unit_price = Decimal(item_data["unit_price"])
    discount = Decimal(item_data.get("discount_amount", Decimal("0.00")))
    tax_rate_obj = item_data.get("tax_rate")
    tax_pct = (
        tax_rate_obj.rate
        if isinstance(tax_rate_obj, TaxRate)
        else Decimal(item_data.get("tax_rate_snapshot", Decimal("0.00")))
    )
    gross = _money(qty * unit_price)
    if discount > gross:
        raise ValidationError("Item discount cannot exceed line gross amount.")
    taxable = gross - discount
    tax_amt = _money(taxable * tax_pct / Decimal("100"))
    line_total = _money(taxable + tax_amt)
    return {
        "gross": gross,
        "discount": discount,
        "tax_pct": tax_pct,
        "tax_amount": tax_amt,
        "line_total": line_total,
    }


class SalesService:
    @staticmethod
    def _next_quotation_number() -> str:
        settings_obj = CompanySettings.objects.select_for_update().first()
        if settings_obj is None:
            settings_obj = CompanySettings.objects.create()
        num = settings_obj.next_quotation_number
        prefix = settings_obj.quotation_prefix or "QT-"
        settings_obj.next_quotation_number = num + 1
        settings_obj.save(update_fields=["next_quotation_number", "updated_at"])
        return f"{prefix}{num:04d}"

    @staticmethod
    @transaction.atomic
    def create_quotation(*, deal: Deal, items_data: list[dict], actor=None, request=None, **data) -> Quotation:
        if not items_data:
            raise ValidationError("Quotation must include at least one item.")
        q_num = data.pop("quotation_number", None) or SalesService._next_quotation_number()
        quotation = Quotation.objects.create(
            quotation_number=q_num,
            deal=deal,
            customer=data.pop("customer", None) or deal.customer,
            lead=data.pop("lead", None) or deal.lead,
            **data,
        )
        subtotal = Decimal("0.00")
        discount_total = Decimal("0.00")
        tax_total = Decimal("0.00")
        for raw in items_data:
            calc = _compute_line(raw)
            svc: Service | None = raw.get("service")
            QuotationItem.objects.create(
                quotation=quotation,
                service=svc,
                service_name_snapshot=raw.get("service_name_snapshot") or (svc.name if svc else "Service"),
                description=raw.get("description", ""),
                quantity=raw.get("quantity", Decimal("1.00")),
                unit_price=raw["unit_price"],
                discount_amount=calc["discount"],
                tax_rate=raw.get("tax_rate"),
                tax_rate_snapshot=calc["tax_pct"],
                tax_amount=calc["tax_amount"],
                line_total=calc["line_total"],
            )
            subtotal += calc["gross"]
            discount_total += calc["discount"]
            tax_total += calc["tax_amount"]

        quotation.subtotal = _money(subtotal)
        quotation.discount_amount = _money(discount_total)
        quotation.tax_amount = _money(tax_total)
        quotation.total_amount = _money(subtotal - discount_total + tax_total)
        quotation.save(update_fields=["subtotal", "discount_amount", "tax_amount", "total_amount", "updated_at"])

        AuditService.record(
            action="QUOTATION_CREATED",
            entity_type="Quotation",
            entity_id=str(quotation.id),
            actor=actor,
            changes={"quotation_number": quotation.quotation_number, "total": str(quotation.total_amount)},
            request=request,
        )
        return quotation

    @staticmethod
    @transaction.atomic
    def create_proposal(*, deal: Deal, items_data: list[dict], actor=None, request=None, **data) -> Proposal:
        if not items_data:
            raise ValidationError("Proposal must include at least one item.")
        last = Proposal.objects.filter(deal=deal).order_by("-version").first()
        next_version = (last.version + 1) if last else 1
        Proposal.objects.filter(
            deal=deal, status__in=[ProposalStatusChoices.DRAFT, ProposalStatusChoices.SENT]
        ).update(status=ProposalStatusChoices.SUPERSEDED)

        proposal = Proposal.objects.create(
            deal=deal,
            version=next_version,
            **data,
        )
        subtotal = Decimal("0.00")
        discount_total = Decimal("0.00")
        tax_total = Decimal("0.00")
        for raw in items_data:
            calc = _compute_line(raw)
            svc: Service | None = raw.get("service")
            ProposalItem.objects.create(
                proposal=proposal,
                service=svc,
                service_name_snapshot=raw.get("service_name_snapshot") or (svc.name if svc else "Service"),
                description=raw.get("description", ""),
                quantity=raw.get("quantity", Decimal("1.00")),
                unit_price=raw["unit_price"],
                discount_amount=calc["discount"],
                tax_rate_snapshot=calc["tax_pct"],
                tax_amount=calc["tax_amount"],
                line_total=calc["line_total"],
            )
            subtotal += calc["gross"]
            discount_total += calc["discount"]
            tax_total += calc["tax_amount"]

        proposal.subtotal = _money(subtotal)
        proposal.discount_amount = _money(discount_total)
        proposal.tax_amount = _money(tax_total)
        proposal.total_amount = _money(subtotal - discount_total + tax_total)
        proposal.save(update_fields=["subtotal", "discount_amount", "tax_amount", "total_amount", "updated_at"])

        AuditService.record(
            action="PROPOSAL_CREATED",
            entity_type="Proposal",
            entity_id=str(proposal.id),
            actor=actor,
            changes={"deal_id": str(deal.id), "version": proposal.version},
            request=request,
        )
        return proposal

    @staticmethod
    @transaction.atomic
    def accept_proposal(
        proposal_id,
        *,
        actor,
        accepted_by_name: str = "",
        create_contract: bool = False,
        create_services: bool = False,
        request=None,
    ) -> Proposal:
        proposal = Proposal.objects.select_for_update().select_related("deal").get(
            pk=proposal_id, is_archived=False
        )
        if proposal.status == ProposalStatusChoices.ACCEPTED:
            raise ValidationError("Proposal has already been accepted.")
        if proposal.status not in (ProposalStatusChoices.DRAFT, ProposalStatusChoices.SENT):
            raise ValidationError(f"Cannot accept proposal in status {proposal.status}.")

        proposal.status = ProposalStatusChoices.ACCEPTED
        proposal.accepted_at = timezone.now()
        proposal.accepted_by_name = accepted_by_name or getattr(actor, "full_name", "")
        proposal.save(update_fields=["status", "accepted_at", "accepted_by_name", "updated_at"])

        deal = Deal.objects.select_for_update().get(pk=proposal.deal_id)
        deal.stage = DealStageChoices.WON
        deal.expected_value = proposal.total_amount
        deal.probability = 100
        deal.save(update_fields=["stage", "expected_value", "probability", "updated_at"])

        if create_contract and deal.customer and not hasattr(deal, "contract"):
            Contract.objects.create(
                contract_number=f"CTR-{str(deal.id)[:8].upper()}",
                deal=deal,
                customer=deal.customer,
                proposal=proposal,
                title=proposal.title,
                value=proposal.total_amount,
                currency=proposal.currency,
                start_date=timezone.localdate(),
                status=ContractStatusChoices.ACTIVE,
            )

        if create_services and deal.customer:
            for item in proposal.items.select_related("service").all():
                if item.service:
                    CustomerService.objects.create(
                        customer=deal.customer,
                        service=item.service,
                        deal=deal,
                        service_name_snapshot=item.service_name_snapshot,
                        agreed_price=item.line_total,
                        currency=proposal.currency,
                        billing_type=item.service.billing_type,
                    )

        AuditService.record(
            action="PROPOSAL_ACCEPTED",
            entity_type="Proposal",
            entity_id=str(proposal.id),
            actor=actor,
            changes={"deal_id": str(deal.id), "total": str(proposal.total_amount)},
            request=request,
        )
        return proposal

    @staticmethod
    @transaction.atomic
    def reject_proposal(proposal_id, *, actor, reason: str = "", request=None) -> Proposal:
        proposal = Proposal.objects.select_for_update().get(pk=proposal_id, is_archived=False)
        if proposal.status in (ProposalStatusChoices.ACCEPTED, ProposalStatusChoices.REJECTED):
            raise ValidationError(f"Cannot reject proposal in status {proposal.status}.")
        proposal.status = ProposalStatusChoices.REJECTED
        proposal.rejection_reason = reason
        proposal.save(update_fields=["status", "rejection_reason", "updated_at"])
        AuditService.record(
            action="PROPOSAL_REJECTED",
            entity_type="Proposal",
            entity_id=str(proposal.id),
            actor=actor,
            changes={"reason": reason},
            request=request,
        )
        return proposal

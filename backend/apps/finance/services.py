from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.services import AuditService
from apps.company.models import CompanySettings
from apps.company.models import TaxRate
from apps.services.models import Service

from .models import (
    CreditNote,
    Invoice,
    InvoiceItem,
    InvoiceStatusChoices,
    Payment,
    PaymentAllocation,
    Refund,
)

TWO_PLACES = Decimal("0.01")


def _money(val: Decimal) -> Decimal:
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


class FinanceService:
    @staticmethod
    def _next_invoice_number() -> str:
        settings_obj = CompanySettings.objects.select_for_update().first()
        if settings_obj is None:
            settings_obj = CompanySettings.objects.create()
        num = settings_obj.next_invoice_number
        prefix = settings_obj.invoice_prefix or "INV-"
        settings_obj.next_invoice_number = num + 1
        settings_obj.save(update_fields=["next_invoice_number", "updated_at"])
        return f"{prefix}{num:04d}"

    @staticmethod
    @transaction.atomic
    def create_invoice(*, customer, items_data: list[dict], actor=None, request=None, **data) -> Invoice:
        if not items_data:
            raise ValidationError("Invoice must include at least one line item.")
        inv_num = data.pop("invoice_number", None) or FinanceService._next_invoice_number()
        invoice = Invoice.objects.create(
            invoice_number=inv_num,
            customer=customer,
            **data,
        )

        subtotal = Decimal("0.00")
        discount_total = Decimal("0.00")
        tax_total = Decimal("0.00")
        for raw in items_data:
            qty = Decimal(raw.get("quantity", Decimal("1.00")))
            unit_price = Decimal(raw["unit_price"])
            discount = Decimal(raw.get("discount_amount", Decimal("0.00")))
            tax_rate_obj = raw.get("tax_rate")
            tax_pct = (
                tax_rate_obj.rate
                if isinstance(tax_rate_obj, TaxRate)
                else Decimal(raw.get("tax_rate_snapshot", Decimal("0.00")))
            )
            gross = _money(qty * unit_price)
            if discount > gross:
                raise ValidationError("Invoice item discount cannot exceed gross amount.")
            taxable = gross - discount
            tax_amt = _money(taxable * tax_pct / Decimal("100"))
            line_total = _money(taxable + tax_amt)

            svc: Service | None = raw.get("service")
            InvoiceItem.objects.create(
                invoice=invoice,
                service=svc,
                description=raw.get("description") or (svc.name if svc else "Service"),
                quantity=qty,
                unit_price=unit_price,
                discount_amount=discount,
                tax_rate_snapshot=tax_pct,
                tax_amount=tax_amt,
                line_total=line_total,
            )
            subtotal += gross
            discount_total += discount
            tax_total += tax_amt

        total = _money(subtotal - discount_total + tax_total)
        invoice.subtotal = _money(subtotal)
        invoice.discount_amount = _money(discount_total)
        invoice.tax_amount = _money(tax_total)
        invoice.total_amount = total
        invoice.balance_due = total
        invoice.save(
            update_fields=[
                "subtotal",
                "discount_amount",
                "tax_amount",
                "total_amount",
                "balance_due",
                "updated_at",
            ]
        )

        AuditService.record(
            action="INVOICE_CREATED",
            entity_type="Invoice",
            entity_id=str(invoice.id),
            actor=actor,
            changes={"invoice_number": invoice.invoice_number, "total": str(invoice.total_amount)},
            request=request,
        )
        return invoice

    @staticmethod
    @transaction.atomic
    def issue_invoice(invoice_id, *, actor=None, request=None) -> Invoice:
        invoice = Invoice.objects.select_for_update().prefetch_related("items").get(
            pk=invoice_id, is_archived=False
        )
        if invoice.status != InvoiceStatusChoices.DRAFT:
            raise ValidationError(f"Only DRAFT invoices can be issued (current: {invoice.status}).")

        today = timezone.localdate()
        invoice.status = InvoiceStatusChoices.ISSUED
        invoice.issued_at = timezone.now()
        if not invoice.issue_date:
            invoice.issue_date = today
        if not invoice.due_date:
            invoice.due_date = today + timezone.timedelta(days=15)

        invoice.snapshot = {
            "invoice_number": invoice.invoice_number,
            "customer_id": str(invoice.customer_id),
            "customer_name": invoice.customer.name,
            "currency": invoice.currency,
            "subtotal": str(invoice.subtotal),
            "discount_amount": str(invoice.discount_amount),
            "tax_amount": str(invoice.tax_amount),
            "total_amount": str(invoice.total_amount),
            "items": [
                {
                    "description": item.description,
                    "quantity": str(item.quantity),
                    "unit_price": str(item.unit_price),
                    "discount_amount": str(item.discount_amount),
                    "tax_rate_snapshot": str(item.tax_rate_snapshot),
                    "tax_amount": str(item.tax_amount),
                    "line_total": str(item.line_total),
                }
                for item in invoice.items.all()
            ],
        }
        invoice.save(
            update_fields=["status", "issued_at", "issue_date", "due_date", "snapshot", "updated_at"]
        )
        AuditService.record(
            action="INVOICE_ISSUED",
            entity_type="Invoice",
            entity_id=str(invoice.id),
            actor=actor,
            changes={"invoice_number": invoice.invoice_number},
            request=request,
        )
        return invoice

    @staticmethod
    @transaction.atomic
    def record_payment(*, customer, amount: Decimal, actor=None, request=None, **data) -> Payment:
        count = Payment.objects.count() + 1
        pay_num = data.pop("payment_number", None) or f"PAY-{count:05d}"
        payment = Payment.objects.create(
            payment_number=pay_num,
            customer=customer,
            amount=amount,
            **data,
        )
        AuditService.record(
            action="PAYMENT_RECORDED",
            entity_type="Payment",
            entity_id=str(payment.id),
            actor=actor,
            changes={"payment_number": payment.payment_number, "amount": str(payment.amount)},
            request=request,
        )
        return payment

    @staticmethod
    @transaction.atomic
    def allocate_payment(
        payment_id,
        *,
        invoice_id,
        amount: Decimal,
        notes: str = "",
        actor=None,
        request=None,
    ) -> PaymentAllocation:
        if amount <= Decimal("0.00"):
            raise ValidationError("Allocation amount must be greater than zero.")

        payment = Payment.objects.select_for_update().get(pk=payment_id, is_archived=False)
        invoice = Invoice.objects.select_for_update().get(pk=invoice_id, is_archived=False)

        if payment.customer_id != invoice.customer_id:
            raise ValidationError("Payment and invoice must belong to the same customer.")
        if invoice.status not in (
            InvoiceStatusChoices.ISSUED,
            InvoiceStatusChoices.PARTIALLY_PAID,
            InvoiceStatusChoices.OVERDUE,
        ):
            raise ValidationError(f"Cannot allocate payment to invoice in status {invoice.status}.")

        unallocated = payment.amount - payment.allocated_amount
        if amount > unallocated:
            raise ValidationError(f"Allocation exceeds unallocated payment balance ({unallocated}).")
        if amount > invoice.balance_due:
            raise ValidationError(f"Allocation exceeds invoice balance due ({invoice.balance_due}).")

        allocation = PaymentAllocation.objects.create(
            payment=payment,
            invoice=invoice,
            amount=amount,
            notes=notes,
        )

        payment.allocated_amount = _money(payment.allocated_amount + amount)
        payment.save(update_fields=["allocated_amount", "updated_at"])

        invoice.amount_paid = _money(invoice.amount_paid + amount)
        invoice.balance_due = _money(invoice.total_amount - invoice.amount_paid)
        if invoice.balance_due == Decimal("0.00"):
            invoice.status = InvoiceStatusChoices.PAID
        else:
            invoice.status = InvoiceStatusChoices.PARTIALLY_PAID
        invoice.save(update_fields=["amount_paid", "balance_due", "status", "updated_at"])

        AuditService.record(
            action="PAYMENT_ALLOCATED",
            entity_type="PaymentAllocation",
            entity_id=str(allocation.id),
            actor=actor,
            changes={
                "payment_id": str(payment.id),
                "invoice_id": str(invoice.id),
                "amount": str(amount),
                "invoice_balance_due": str(invoice.balance_due),
            },
            request=request,
        )
        return allocation

    @staticmethod
    @transaction.atomic
    def issue_credit_note(*, invoice_id, amount: Decimal, reason: str, actor=None, request=None) -> CreditNote:
        invoice = Invoice.objects.select_for_update().get(pk=invoice_id, is_archived=False)
        if amount <= Decimal("0.00") or amount > invoice.balance_due:
            raise ValidationError("Credit note amount must be > 0 and <= invoice balance due.")
        count = CreditNote.objects.count() + 1
        cn = CreditNote.objects.create(
            credit_note_number=f"CN-{count:05d}",
            invoice=invoice,
            customer=invoice.customer,
            amount=amount,
            reason=reason,
            issued_date=timezone.localdate(),
        )
        invoice.balance_due = _money(invoice.balance_due - amount)
        if invoice.balance_due == Decimal("0.00") and invoice.status in (
            InvoiceStatusChoices.ISSUED,
            InvoiceStatusChoices.PARTIALLY_PAID,
            InvoiceStatusChoices.OVERDUE,
        ):
            invoice.status = InvoiceStatusChoices.PAID
        invoice.save(update_fields=["balance_due", "status", "updated_at"])
        AuditService.record(
            action="CREDIT_NOTE_ISSUED",
            entity_type="CreditNote",
            entity_id=str(cn.id),
            actor=actor,
            changes={"invoice_id": str(invoice.id), "amount": str(amount)},
            request=request,
        )
        return cn

    @staticmethod
    @transaction.atomic
    def create_refund(*, payment_id, amount: Decimal, reason: str, reference_number: str = "", actor=None, request=None) -> Refund:
        payment = Payment.objects.select_for_update().get(pk=payment_id, is_archived=False)
        unallocated = payment.amount - payment.allocated_amount
        if amount <= Decimal("0.00") or amount > unallocated:
            raise ValidationError("Refund amount must be > 0 and <= unallocated payment balance.")
        count = Refund.objects.count() + 1
        refund = Refund.objects.create(
            refund_number=f"REF-{count:05d}",
            payment=payment,
            customer=payment.customer,
            amount=amount,
            refund_date=timezone.localdate(),
            reason=reason,
            reference_number=reference_number,
        )
        AuditService.record(
            action="REFUND_RECORDED",
            entity_type="Refund",
            entity_id=str(refund.id),
            actor=actor,
            changes={"payment_id": str(payment.id), "amount": str(amount)},
            request=request,
        )
        return refund

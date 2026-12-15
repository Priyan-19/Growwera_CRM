from decimal import Decimal
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.finance.models import Expense, Invoice, InvoiceStatusChoices
from apps.leads.models import Lead
from apps.projects.models import Project
from apps.sales.models import Deal
from apps.services.models import CustomerService, CustomerServiceStatusChoices


class ReportService:
    @staticmethod
    def generate(report_name: str, *, date_from=None, date_to=None) -> list[dict]:
        if report_name == "lead-sources":
            qs = Lead.objects.filter(is_archived=False)
            if date_from:
                qs = qs.filter(created_at__date__gte=date_from)
            if date_to:
                qs = qs.filter(created_at__date__lte=date_to)
            return [
                {"source": r["source__name"] or "Unspecified", "count": r["count"]}
                for r in qs.values("source__name").annotate(count=Count("id")).order_by("-count")
            ]

        if report_name == "sales-pipeline":
            return [
                {
                    "stage": r["stage"],
                    "count": r["count"],
                    "total_value": str(r["total_value"] or Decimal("0.00")),
                }
                for r in Deal.objects.filter(is_archived=False)
                .values("stage")
                .annotate(count=Count("id"), total_value=Sum("expected_value"))
                .order_by("stage")
            ]

        if report_name == "monthly-revenue":
            qs = Invoice.objects.filter(
                is_archived=False,
                issue_date__isnull=False,
                status__in=[
                    InvoiceStatusChoices.ISSUED,
                    InvoiceStatusChoices.PARTIALLY_PAID,
                    InvoiceStatusChoices.PAID,
                    InvoiceStatusChoices.OVERDUE,
                ],
            )
            if date_from:
                qs = qs.filter(issue_date__gte=date_from)
            if date_to:
                qs = qs.filter(issue_date__lte=date_to)
            return [
                {
                    "month": r["month"].strftime("%Y-%m") if r["month"] else "",
                    "invoiced": str(r["invoiced"] or Decimal("0.00")),
                    "collected": str(r["collected"] or Decimal("0.00")),
                }
                for r in qs.annotate(month=TruncMonth("issue_date"))
                .values("month")
                .annotate(invoiced=Sum("total_amount"), collected=Sum("amount_paid"))
                .order_by("month")
            ]

        if report_name == "revenue-by-customer":
            qs = Invoice.objects.filter(
                is_archived=False,
                status__in=[
                    InvoiceStatusChoices.ISSUED,
                    InvoiceStatusChoices.PARTIALLY_PAID,
                    InvoiceStatusChoices.PAID,
                    InvoiceStatusChoices.OVERDUE,
                ],
            )
            return [
                {
                    "customer": r["customer__name"],
                    "invoiced": str(r["invoiced"] or Decimal("0.00")),
                    "outstanding": str(r["outstanding"] or Decimal("0.00")),
                }
                for r in qs.values("customer__name")
                .annotate(invoiced=Sum("total_amount"), outstanding=Sum("balance_due"))
                .order_by("-invoiced")
            ]

        if report_name == "expenses":
            qs = Expense.objects.filter(is_archived=False)
            if date_from:
                qs = qs.filter(expense_date__gte=date_from)
            if date_to:
                qs = qs.filter(expense_date__lte=date_to)
            return [
                {
                    "category": r["category__name"],
                    "count": r["count"],
                    "total_amount": str(r["total_amount"] or Decimal("0.00")),
                }
                for r in qs.values("category__name")
                .annotate(count=Count("id"), total_amount=Sum("amount"))
                .order_by("-total_amount")
            ]

        if report_name == "outstanding-payments":
            return [
                {
                    "invoice_number": inv.invoice_number,
                    "customer": inv.customer.name,
                    "due_date": inv.due_date.isoformat() if inv.due_date else "",
                    "total_amount": str(inv.total_amount),
                    "balance_due": str(inv.balance_due),
                    "status": inv.status,
                }
                for inv in Invoice.objects.filter(
                    is_archived=False, balance_due__gt=Decimal("0.00")
                ).select_related("customer")
            ]

        if report_name == "project-completion":
            return [
                {"status": r["status"], "count": r["count"]}
                for r in Project.objects.filter(is_archived=False)
                .values("status")
                .annotate(count=Count("id"))
                .order_by("status")
            ]

        if report_name == "renewals":
            today = timezone.localdate()
            return [
                {
                    "customer": cs.customer.name,
                    "service": cs.service_name_snapshot,
                    "renewal_date": cs.renewal_date.isoformat() if cs.renewal_date else "",
                    "agreed_price": str(cs.agreed_price),
                }
                for cs in CustomerService.objects.filter(
                    is_archived=False,
                    status=CustomerServiceStatusChoices.ACTIVE,
                    renewal_date__gte=today,
                )
                .select_related("customer")
                .order_by("renewal_date")
            ]

        raise ValueError(f"Unknown report: {report_name}")

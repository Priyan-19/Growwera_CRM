from decimal import Decimal
from django.db.models import Count, Sum
from django.utils import timezone

from apps.communication.models import Activity
from apps.customers.models import Customer, CustomerStatusChoices
from apps.finance.models import Expense, Invoice, InvoiceStatusChoices, Payment
from apps.leads.models import Lead, LeadStatusChoices
from apps.projects.models import Project, ProjectStatusChoices
from apps.tasks.models import Task, TaskStatusChoices


class DashboardService:
    @staticmethod
    def get_overview(*, date_from=None, date_to=None) -> dict:
        today = timezone.localdate()

        leads_qs = Lead.objects.filter(is_archived=False)
        invoices_qs = Invoice.objects.filter(
            is_archived=False,
            status__in=[
                InvoiceStatusChoices.ISSUED,
                InvoiceStatusChoices.PARTIALLY_PAID,
                InvoiceStatusChoices.PAID,
                InvoiceStatusChoices.OVERDUE,
            ],
        )
        payments_qs = Payment.objects.filter(is_archived=False)
        expenses_qs = Expense.objects.filter(is_archived=False)

        if date_from:
            leads_qs = leads_qs.filter(created_at__date__gte=date_from)
            invoices_qs = invoices_qs.filter(issue_date__gte=date_from)
            payments_qs = payments_qs.filter(payment_date__gte=date_from)
            expenses_qs = expenses_qs.filter(expense_date__gte=date_from)
        if date_to:
            leads_qs = leads_qs.filter(created_at__date__lte=date_to)
            invoices_qs = invoices_qs.filter(issue_date__lte=date_to)
            payments_qs = payments_qs.filter(payment_date__lte=date_to)
            expenses_qs = expenses_qs.filter(expense_date__lte=date_to)

        inv_agg = invoices_qs.aggregate(
            invoiced=Sum("total_amount"),
            outstanding=Sum("balance_due"),
        )
        pay_agg = payments_qs.aggregate(received=Sum("amount"))
        exp_agg = expenses_qs.aggregate(total_expenses=Sum("amount"))

        active_projects = Project.objects.filter(
            is_archived=False,
            status__in=[
                ProjectStatusChoices.PLANNING,
                ProjectStatusChoices.NOT_STARTED,
                ProjectStatusChoices.IN_PROGRESS,
                ProjectStatusChoices.ON_HOLD,
                ProjectStatusChoices.REVIEW,
            ],
        ).count()
        completed_projects = Project.objects.filter(
            is_archived=False, status=ProjectStatusChoices.COMPLETED
        ).count()

        pending_tasks = Task.objects.filter(
            is_archived=False,
            status__in=[TaskStatusChoices.TODO, TaskStatusChoices.IN_PROGRESS, TaskStatusChoices.IN_REVIEW, TaskStatusChoices.BLOCKED],
        ).count()
        overdue_tasks = Task.objects.filter(
            is_archived=False,
            due_date__lt=today,
            status__in=[TaskStatusChoices.TODO, TaskStatusChoices.IN_PROGRESS, TaskStatusChoices.IN_REVIEW, TaskStatusChoices.BLOCKED],
        ).count()

        overdue_invoices = Invoice.objects.filter(
            is_archived=False,
            due_date__lt=today,
            balance_due__gt=Decimal("0.00"),
            status__in=[InvoiceStatusChoices.ISSUED, InvoiceStatusChoices.PARTIALLY_PAID, InvoiceStatusChoices.OVERDUE],
        ).count()

        upcoming_follow_ups = Lead.objects.filter(
            is_archived=False,
            follow_up_date__gte=today,
            follow_up_date__lte=today + timezone.timedelta(days=7),
        ).count()

        lead_pipeline = list(
            leads_qs.values("status").annotate(count=Count("id")).order_by("status")
        )
        project_summary = list(
            Project.objects.filter(is_archived=False)
            .values("status")
            .annotate(count=Count("id"))
            .order_by("status")
        )
        recent_activities = [
            {
                "id": str(a.id),
                "activity_type": a.activity_type,
                "subject": a.subject,
                "activity_at": a.activity_at.isoformat(),
            }
            for a in Activity.objects.order_by("-activity_at")[:10]
        ]

        return {
            "total_leads": leads_qs.count(),
            "new_leads": leads_qs.filter(status=LeadStatusChoices.NEW).count(),
            "active_customers": Customer.objects.filter(
                is_archived=False, status=CustomerStatusChoices.ACTIVE
            ).count(),
            "active_projects": active_projects,
            "completed_projects": completed_projects,
            "invoiced_revenue": str(inv_agg["invoiced"] or Decimal("0.00")),
            "received_payments": str(pay_agg["received"] or Decimal("0.00")),
            "outstanding_payments": str(inv_agg["outstanding"] or Decimal("0.00")),
            "total_expenses": str(exp_agg["total_expenses"] or Decimal("0.00")),
            "overdue_invoices": overdue_invoices,
            "pending_tasks": pending_tasks,
            "overdue_tasks": overdue_tasks,
            "upcoming_follow_ups": upcoming_follow_ups,
            "lead_pipeline_summary": lead_pipeline,
            "project_status_summary": project_summary,
            "recent_activities": recent_activities,
        }

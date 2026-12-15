import uuid
from typing import Optional
import strawberry
from strawberry.extensions import QueryDepthLimiter
from strawberry.types import Info

from apps.customers.models import Customer
from apps.dashboard.services import DashboardService
from apps.projects.models import Project
from apps.sales.models import Deal
from common.permissions import require_graphql_permission
from django.db.models import Count, Sum


@strawberry.type
class StatusCountType:
    status: str
    count: int


@strawberry.type
class DashboardOverviewType:
    total_leads: int
    new_leads: int
    active_customers: int
    active_projects: int
    completed_projects: int
    invoiced_revenue: str
    received_payments: str
    outstanding_payments: str
    total_expenses: str
    overdue_invoices: int
    pending_tasks: int
    overdue_tasks: int
    upcoming_follow_ups: int


@strawberry.type
class ContactSummaryType:
    id: strawberry.ID
    first_name: str
    last_name: str
    email: str
    phone: str
    is_primary: bool


@strawberry.type
class CustomerServiceSummaryType:
    id: strawberry.ID
    name: str
    status: str
    agreed_price: str


@strawberry.type
class ProjectSummaryType:
    id: strawberry.ID
    name: str
    status: str
    priority: str


@strawberry.type
class InvoiceSummaryType:
    id: strawberry.ID
    invoice_number: str
    status: str
    total_amount: str
    balance_due: str


@strawberry.type
class Customer360Type:
    id: strawberry.ID
    name: str
    email: str
    phone: str
    gstin: str
    status: str
    contacts: list[ContactSummaryType]
    services: list[CustomerServiceSummaryType]
    projects: list[ProjectSummaryType]
    invoices: list[InvoiceSummaryType]


@strawberry.type
class PipelineStageType:
    stage: str
    count: int
    total_value: str


@strawberry.type
class Query:
    @strawberry.field
    def health(self, info: Info) -> str:
        require_graphql_permission(info)
        return "ok"

    @strawberry.field
    def dashboard_overview(
        self,
        info: Info,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> DashboardOverviewType:
        require_graphql_permission(info, "dashboard.view")
        data = DashboardService.get_overview(date_from=date_from, date_to=date_to)
        return DashboardOverviewType(
            total_leads=data["total_leads"],
            new_leads=data["new_leads"],
            active_customers=data["active_customers"],
            active_projects=data["active_projects"],
            completed_projects=data["completed_projects"],
            invoiced_revenue=data["invoiced_revenue"],
            received_payments=data["received_payments"],
            outstanding_payments=data["outstanding_payments"],
            total_expenses=data["total_expenses"],
            overdue_invoices=data["overdue_invoices"],
            pending_tasks=data["pending_tasks"],
            overdue_tasks=data["overdue_tasks"],
            upcoming_follow_ups=data["upcoming_follow_ups"],
        )

    @strawberry.field
    def customer(self, info: Info, id: strawberry.ID) -> Optional[Customer360Type]:
        require_graphql_permission(info, "customers.view")
        c = (
            Customer.objects.filter(pk=uuid.UUID(str(id)), is_archived=False)
            .prefetch_related("contacts", "customer_services", "projects", "invoices")
            .first()
        )
        if not c:
            return None
        return Customer360Type(
            id=strawberry.ID(str(c.id)),
            name=c.name,
            email=c.email,
            phone=c.phone,
            gstin=c.gstin,
            status=c.status,
            contacts=[
                ContactSummaryType(
                    id=strawberry.ID(str(ct.id)),
                    first_name=ct.first_name,
                    last_name=ct.last_name,
                    email=ct.email,
                    phone=ct.phone,
                    is_primary=ct.is_primary,
                )
                for ct in c.contacts.filter(is_archived=False)
            ],
            services=[
                CustomerServiceSummaryType(
                    id=strawberry.ID(str(cs.id)),
                    name=cs.service_name_snapshot,
                    status=cs.status,
                    agreed_price=str(cs.agreed_price),
                )
                for cs in c.customer_services.filter(is_archived=False)
            ],
            projects=[
                ProjectSummaryType(
                    id=strawberry.ID(str(p.id)),
                    name=p.name,
                    status=p.status,
                    priority=p.priority,
                )
                for p in c.projects.filter(is_archived=False)
            ],
            invoices=[
                InvoiceSummaryType(
                    id=strawberry.ID(str(inv.id)),
                    invoice_number=inv.invoice_number,
                    status=inv.status,
                    total_amount=str(inv.total_amount),
                    balance_due=str(inv.balance_due),
                )
                for inv in c.invoices.filter(is_archived=False)
            ],
        )

    @strawberry.field
    def sales_pipeline(self, info: Info) -> list[PipelineStageType]:
        require_graphql_permission(info, "sales.view")
        rows = (
            Deal.objects.filter(is_archived=False)
            .values("stage")
            .annotate(count=Count("id"), total_value=Sum("expected_value"))
            .order_by("stage")
        )
        return [
            PipelineStageType(
                stage=r["stage"],
                count=r["count"],
                total_value=str(r["total_value"] or "0.00"),
            )
            for r in rows
        ]


schema = strawberry.Schema(
    query=Query,
    extensions=[
        lambda: QueryDepthLimiter(max_depth=8),
    ],
)

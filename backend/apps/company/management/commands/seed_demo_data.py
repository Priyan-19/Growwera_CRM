from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.communication.models import (
    Activity,
    ActivityTypeChoices,
    Ticket,
    TicketMessage,
    TicketPriorityChoices,
    TicketStatusChoices,
)
from apps.company.models import CompanySettings, TaxRate, TaxTypeChoices
from apps.contacts.models import Contact
from apps.customers.models import Customer, CustomerStatusChoices, CustomerTypeChoices
from apps.employees.models import Department, Employee, EmploymentStatusChoices
from apps.finance.models import (
    Expense,
    ExpenseCategory,
    InvoiceStatusChoices,
    PaymentMethodChoices,
)
from apps.finance.services import FinanceService
from apps.leads.models import Lead, LeadPriorityChoices, LeadSource, LeadStatusChoices
from apps.leads.services import LeadManagementService
from apps.notifications.models import Notification, NotificationTypeChoices
from apps.projects.models import (
    ApprovalStatusChoices,
    Project,
    ProjectMilestone,
    ProjectPriorityChoices,
    ProjectStatusChoices,
    ProjectTemplate,
    ProjectTemplateTask,
)
from apps.sales.models import Deal, DealStageChoices
from apps.sales.services import SalesService
from apps.services.models import BillingTypeChoices, Service, ServiceCategory
from apps.tasks.models import Task, TaskPriorityChoices, TaskStatusChoices
from apps.users.models import Permission, Role, RolePermission, UserRole, UserRoleChoices

User = get_user_model()


class Command(BaseCommand):
    help = "Populate realistic development/demo data for Growwera CRM (explicitly invoked only)."

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()

        # 1. Users & RBAC
        owner, created = User.objects.get_or_create(
            email="owner@growwera.in",
            defaults={
                "full_name": "Priyan (Owner)",
                "role": UserRoleChoices.OWNER,
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
        )
        if created:
            owner.set_password("Growwera@2026!")
            owner.save()

        admin_user, created = User.objects.get_or_create(
            email="ananya@growwera.in",
            defaults={
                "full_name": "Ananya Rao",
                "role": UserRoleChoices.ADMIN,
                "is_active": True,
            },
        )
        if created:
            admin_user.set_password("Growwera@2026!")
            admin_user.save()

        perm_codes = [
            ("dashboard.view", "dashboard"),
            ("leads.view", "leads"),
            ("leads.manage", "leads"),
            ("leads.convert", "leads"),
            ("customers.view", "customers"),
            ("customers.manage", "customers"),
            ("sales.view", "sales"),
            ("sales.manage", "sales"),
            ("services.view", "services"),
            ("services.manage", "services"),
            ("projects.view", "projects"),
            ("projects.manage", "projects"),
            ("tasks.view", "tasks"),
            ("tasks.manage", "tasks"),
            ("finance.view", "finance"),
            ("finance.manage", "finance"),
            ("employees.view", "employees"),
            ("communication.view", "communication"),
            ("communication.manage", "communication"),
            ("documents.view", "documents"),
            ("documents.manage", "documents"),
            ("reports.view", "reports"),
        ]
        role, _ = Role.objects.get_or_create(
            name="Operations Manager",
            defaults={"description": "Full operational access excluding sensitive HR salaries"},
        )
        for code, mod in perm_codes:
            perm, _ = Permission.objects.get_or_create(
                code=code, defaults={"name": code, "module": mod}
            )
            RolePermission.objects.get_or_create(role=role, permission=perm)
        UserRole.objects.get_or_create(user=admin_user, role=role)

        # 2. Company Settings & Tax Rates
        settings_obj = CompanySettings.objects.first() or CompanySettings.objects.create()
        settings_obj.company_name = "Growwera Digital Agency Pvt Ltd"
        settings_obj.legal_name = "Growwera Digital Agency Private Limited"
        settings_obj.country = "India"
        settings_obj.default_currency = "INR"
        settings_obj.timezone = "Asia/Kolkata"
        settings_obj.gst_enabled = True
        settings_obj.gstin = "27AABCG4821K1Z5"
        settings_obj.email = "hello@growwera.in"
        settings_obj.city = "Bengaluru"
        settings_obj.state = "Karnataka"
        settings_obj.save()

        gst18, _ = TaxRate.objects.get_or_create(
            name="GST 18%",
            defaults={"rate": Decimal("18.00"), "tax_type": TaxTypeChoices.GST, "is_default": True},
        )
        TaxRate.objects.get_or_create(
            name="GST 12%",
            defaults={"rate": Decimal("12.00"), "tax_type": TaxTypeChoices.GST, "is_default": False},
        )

        # Avoid duplicating demo business records if already seeded
        if Customer.objects.exists():
            self.stdout.write(self.style.WARNING("Demo business data already exists. Skipping duplicate seed."))
            return

        # 3. Service Categories & Catalog
        cat_web, _ = ServiceCategory.objects.get_or_create(name="Web Engineering")
        cat_growth, _ = ServiceCategory.objects.get_or_create(name="Growth Marketing")
        cat_erp, _ = ServiceCategory.objects.get_or_create(name="Enterprise Systems")

        svc_web = Service.objects.create(
            category=cat_web,
            name="E-Commerce Storefront Revamp",
            description="UI/UX, storefront build, and payment gateway",
            default_price=Decimal("360000.00"),
            billing_type=BillingTypeChoices.ONE_TIME,
            estimated_delivery_days=45,
        )
        svc_seo = Service.objects.create(
            category=cat_growth,
            name="SEO & Growth Retainer",
            description="Technical SEO, content sprints, monthly reporting",
            default_price=Decimal("65000.00"),
            billing_type=BillingTypeChoices.MONTHLY,
            estimated_delivery_days=30,
        )
        svc_crm = Service.objects.create(
            category=cat_erp,
            name="CRM Implementation & Migration",
            description="Schema setup, PostgreSQL migration, team onboarding",
            default_price=Decimal("450000.00"),
            billing_type=BillingTypeChoices.ONE_TIME,
            estimated_delivery_days=40,
        )

        # 4. Lead Sources & Leads
        src_web, _ = LeadSource.objects.get_or_create(name="Website")
        src_ref, _ = LeadSource.objects.get_or_create(name="Referral")
        src_li, _ = LeadSource.objects.get_or_create(name="LinkedIn")

        lead_kaveri = LeadManagementService.create_lead(
            name="Aarav Mehta",
            company_name="Kaveri Retail Systems",
            email="aarav@kaveriretail.in",
            phone="+91 98204 51209",
            source=src_web,
            expected_budget=Decimal("480000.00"),
            priority=LeadPriorityChoices.HIGH,
            status=LeadStatusChoices.QUALIFIED,
            assigned_to=admin_user,
            follow_up_date=today + timedelta(days=1),
            interested_service_ids=[svc_web.id, svc_seo.id],
            notes="Requested storefront migration + SEO retainer.",
            actor=owner,
        )
        lead_zestora = LeadManagementService.create_lead(
            name="Devendra Patil",
            company_name="Zestora Foods Pvt Ltd",
            email="devendra@zestorafoods.in",
            phone="+91 98112 77341",
            source=src_ref,
            expected_budget=Decimal("450000.00"),
            priority=LeadPriorityChoices.URGENT,
            status=LeadStatusChoices.QUALIFIED,
            assigned_to=owner,
            follow_up_date=today,
            interested_service_ids=[svc_crm.id],
            actor=owner,
        )
        LeadManagementService.create_lead(
            name="Sneha Deshmukh",
            company_name="Nivara Foods",
            email="sneha@nivarafoods.in",
            phone="+91 97654 22190",
            source=src_ref,
            expected_budget=Decimal("240000.00"),
            priority=LeadPriorityChoices.MEDIUM,
            status=LeadStatusChoices.PROPOSAL_SENT,
            assigned_to=admin_user,
            follow_up_date=today + timedelta(days=2),
            interested_service_ids=[svc_seo.id],
            actor=owner,
        )
        LeadManagementService.create_lead(
            name="Rohan Kulkarni",
            company_name="Veda HealthTech",
            email="rohan@vedahealth.in",
            phone="+91 99801 44312",
            source=src_li,
            expected_budget=Decimal("620000.00"),
            priority=LeadPriorityChoices.HIGH,
            status=LeadStatusChoices.NEW,
            assigned_to=admin_user,
            follow_up_date=today + timedelta(days=3),
            interested_service_ids=[svc_crm.id],
            actor=owner,
        )
        LeadManagementService.create_lead(
            name="Meera Iyer",
            company_name="Prana Textiles",
            email="meera@pranatextiles.in",
            phone="+91 98450 61902",
            source=src_web,
            expected_budget=Decimal("180000.00"),
            priority=LeadPriorityChoices.LOW,
            status=LeadStatusChoices.CONTACTED,
            follow_up_date=today + timedelta(days=5),
            actor=owner,
        )

        # 5. Convert 2 Leads -> Customers + Create 1 Direct Customer
        conv_kaveri = LeadManagementService.convert_lead(lead_kaveri.id, actor=owner)
        conv_zestora = LeadManagementService.convert_lead(lead_zestora.id, actor=owner)
        cust_kaveri = conv_kaveri.customer
        cust_kaveri.gstin = "27AABCK1234M1Z1"
        cust_kaveri.save()

        cust_zestora = conv_zestora.customer
        cust_zestora.gstin = "29AABCZ9876K1Z2"
        cust_zestora.save()

        cust_meridian = Customer.objects.create(
            name="Meridian Logistics Pvt Ltd",
            customer_type=CustomerTypeChoices.COMPANY,
            industry="Logistics",
            email="accounts@meridianlogistics.in",
            phone="+91 80 4123 9900",
            gstin="27AABCM4821K1Z5",
            status=CustomerStatusChoices.ACTIVE,
            account_manager=owner,
        )
        Contact.objects.create(
            customer=cust_meridian,
            first_name="Vikram",
            last_name="Joshi",
            email="vikram@meridianlogistics.in",
            phone="+91 98200 11223",
            designation="VP Operations",
            is_primary=True,
        )

        # 6. Sales: Deals, Quotations, Proposals, Contracts, CustomerServices
        deal_kaveri = Deal.objects.create(
            title="E-Commerce Revamp Q4",
            lead=lead_kaveri,
            customer=cust_kaveri,
            stage=DealStageChoices.NEGOTIATION,
            expected_value=Decimal("425000.00"),
            probability=75,
            assigned_to=admin_user,
        )
        qt_kaveri = SalesService.create_quotation(
            deal=deal_kaveri,
            actor=owner,
            items_data=[
                {
                    "service": svc_web,
                    "quantity": Decimal("1.00"),
                    "unit_price": Decimal("360000.00"),
                    "discount_amount": Decimal("20000.00"),
                    "tax_rate": gst18,
                },
                {
                    "service": svc_seo,
                    "quantity": Decimal("1.00"),
                    "unit_price": Decimal("65000.00"),
                    "discount_amount": Decimal("0.00"),
                    "tax_rate": gst18,
                },
            ],
        )
        prop_kaveri = SalesService.create_proposal(
            deal=deal_kaveri,
            quotation=qt_kaveri,
            title="Kaveri Storefront & SEO Proposal",
            actor=owner,
            items_data=[
                {
                    "service": svc_web,
                    "quantity": Decimal("1.00"),
                    "unit_price": Decimal("360000.00"),
                    "discount_amount": Decimal("20000.00"),
                    "tax_rate_snapshot": Decimal("18.00"),
                },
                {
                    "service": svc_seo,
                    "quantity": Decimal("1.00"),
                    "unit_price": Decimal("65000.00"),
                    "discount_amount": Decimal("0.00"),
                    "tax_rate_snapshot": Decimal("18.00"),
                },
            ],
        )
        SalesService.accept_proposal(
            prop_kaveri.id,
            actor=owner,
            accepted_by_name="Aarav Mehta",
            create_contract=True,
            create_services=True,
        )

        deal_zestora = Deal.objects.create(
            title="Zestora ERP Rollout",
            lead=lead_zestora,
            customer=cust_zestora,
            stage=DealStageChoices.PROPOSAL,
            expected_value=Decimal("450000.00"),
            probability=60,
            assigned_to=owner,
        )

        # 7. Project Template, Projects, Milestones, Tasks
        tmpl = ProjectTemplate.objects.create(
            name="Website Development",
            project_type="Web Engineering",
            default_budget=Decimal("360000.00"),
        )
        ProjectTemplateTask.objects.create(
            template=tmpl, milestone_title="M1: Discovery", title="Information Architecture", order=1
        )
        ProjectTemplateTask.objects.create(
            template=tmpl, milestone_title="M2: Build", title="Storefront Implementation", order=2
        )

        proj_zestora = Project.objects.create(
            name="Zestora ERP Rollout",
            customer=cust_zestora,
            deal=deal_zestora,
            project_type="Enterprise Systems",
            start_date=today - timedelta(days=20),
            due_date=today + timedelta(days=25),
            budget=Decimal("450000.00"),
            manager=owner,
            priority=ProjectPriorityChoices.HIGH,
            status=ProjectStatusChoices.IN_PROGRESS,
        )
        m1 = ProjectMilestone.objects.create(
            project=proj_zestora,
            title="M1: Discovery & Schema",
            due_date=today - timedelta(days=5),
            amount=Decimal("150000.00"),
            status=ApprovalStatusChoices.APPROVED,
            order=1,
        )
        m2 = ProjectMilestone.objects.create(
            project=proj_zestora,
            title="M2: UAT & Data Migration",
            due_date=today + timedelta(days=10),
            amount=Decimal("200000.00"),
            status=ApprovalStatusChoices.SUBMITTED,
            order=2,
        )

        proj_kaveri = Project.objects.create(
            name="Kaveri Storefront Revamp",
            customer=cust_kaveri,
            deal=deal_kaveri,
            project_type="Web Engineering",
            start_date=today - timedelta(days=10),
            due_date=today + timedelta(days=35),
            budget=Decimal("360000.00"),
            manager=admin_user,
            priority=ProjectPriorityChoices.HIGH,
            status=ProjectStatusChoices.PLANNING,
        )

        Task.objects.create(
            title="Verify UAT database migration script",
            project=proj_zestora,
            milestone=m2,
            customer=cust_zestora,
            creator=owner,
            priority=TaskPriorityChoices.HIGH,
            status=TaskStatusChoices.IN_PROGRESS,
            due_date=today + timedelta(days=3),
        )
        Task.objects.create(
            title="Follow up on Nivara Foods Proposal",
            creator=admin_user,
            priority=TaskPriorityChoices.MEDIUM,
            status=TaskStatusChoices.TODO,
            due_date=today + timedelta(days=1),
        )
        Task.objects.create(
            title="Send Meridian Logistics overdue reminder",
            customer=cust_meridian,
            creator=owner,
            priority=TaskPriorityChoices.URGENT,
            status=TaskStatusChoices.TODO,
            due_date=today - timedelta(days=2),
        )
        Task.objects.create(
            title="Approve Kaveri wireframe sign-off",
            project=proj_kaveri,
            customer=cust_kaveri,
            creator=owner,
            priority=TaskPriorityChoices.MEDIUM,
            status=TaskStatusChoices.DONE,
            due_date=today - timedelta(days=1),
        )

        # 8. Finance: Invoices, Payments, Allocations, Expenses
        inv_paid = FinanceService.create_invoice(
            customer=cust_kaveri,
            deal=deal_kaveri,
            project=proj_kaveri,
            issue_date=today - timedelta(days=15),
            due_date=today,
            actor=owner,
            items_data=[
                {
                    "service": svc_web,
                    "description": "Storefront Revamp — Milestone 1",
                    "quantity": Decimal("1.00"),
                    "unit_price": Decimal("180000.00"),
                    "tax_rate": gst18,
                }
            ],
        )
        FinanceService.issue_invoice(inv_paid.id, actor=owner)
        pay1 = FinanceService.record_payment(
            customer=cust_kaveri,
            amount=inv_paid.total_amount,
            payment_date=today - timedelta(days=3),
            payment_method=PaymentMethodChoices.BANK_TRANSFER,
            reference_number="NEFT-882910",
            actor=owner,
        )
        FinanceService.allocate_payment(pay1.id, invoice_id=inv_paid.id, amount=inv_paid.total_amount, actor=owner)

        inv_partial = FinanceService.create_invoice(
            customer=cust_zestora,
            deal=deal_zestora,
            project=proj_zestora,
            milestone=m1,
            issue_date=today - timedelta(days=10),
            due_date=today + timedelta(days=5),
            actor=owner,
            items_data=[
                {
                    "service": svc_crm,
                    "description": "Zestora ERP — Discovery & Schema",
                    "quantity": Decimal("1.00"),
                    "unit_price": Decimal("150000.00"),
                    "tax_rate": gst18,
                }
            ],
        )
        FinanceService.issue_invoice(inv_partial.id, actor=owner)
        pay2 = FinanceService.record_payment(
            customer=cust_zestora,
            amount=Decimal("100000.00"),
            payment_date=today - timedelta(days=1),
            payment_method=PaymentMethodChoices.UPI,
            reference_number="UPI-441092",
            actor=owner,
        )
        FinanceService.allocate_payment(pay2.id, invoice_id=inv_partial.id, amount=Decimal("100000.00"), actor=owner)

        inv_overdue = FinanceService.create_invoice(
            customer=cust_meridian,
            issue_date=today - timedelta(days=25),
            due_date=today - timedelta(days=5),
            actor=owner,
            items_data=[
                {
                    "service": svc_seo,
                    "description": "Monthly Growth Retainer",
                    "quantity": Decimal("1.00"),
                    "unit_price": Decimal("65000.00"),
                    "tax_rate": gst18,
                }
            ],
        )
        FinanceService.issue_invoice(inv_overdue.id, actor=owner)
        inv_overdue.status = InvoiceStatusChoices.OVERDUE
        inv_overdue.save(update_fields=["status", "updated_at"])

        exp_cat, _ = ExpenseCategory.objects.get_or_create(name="Cloud & Infrastructure")
        Expense.objects.create(
            category=exp_cat,
            project=proj_zestora,
            vendor_name="AWS India",
            description="Production PostgreSQL & S3 hosting",
            amount=Decimal("18500.00"),
            tax_amount=Decimal("3330.00"),
            expense_date=today - timedelta(days=4),
        )

        # 9. Employees & Departments
        dept_eng, _ = Department.objects.get_or_create(name="Engineering")
        dept_sales, _ = Department.objects.get_or_create(name="Sales & Growth")
        Employee.objects.create(
            employee_code="EMP-014",
            first_name="Karthik",
            last_name="Nair",
            email="karthik@growwera.in",
            department=dept_eng,
            designation="Technical Lead",
            employment_status=EmploymentStatusChoices.ACTIVE,
            joining_date=today - timedelta(days=420),
        )
        Employee.objects.create(
            employee_code="EMP-019",
            first_name="Ananya",
            last_name="Rao",
            email="ananya@growwera.in",
            department=dept_sales,
            designation="Account Executive",
            employment_status=EmploymentStatusChoices.ACTIVE,
            joining_date=today - timedelta(days=240),
            user=admin_user,
        )

        # 10. Activities, Tickets, Notifications
        Activity.objects.create(
            activity_type=ActivityTypeChoices.CALL,
            subject="Discovery call with Aarav Mehta on storefront scope",
            lead=lead_kaveri,
            customer=cust_kaveri,
            created_by=admin_user,
        )
        Activity.objects.create(
            activity_type=ActivityTypeChoices.APPROVAL,
            subject="Approved Milestone 1 for Zestora ERP Rollout",
            customer=cust_zestora,
            project=proj_zestora,
            created_by=owner,
        )
        tkt = Ticket.objects.create(
            ticket_number="TKT-00409",
            customer=cust_meridian,
            subject="Webhook timeout on fleet GPS sync",
            description="Telemetry endpoint seeing 504 timeouts during batch syncs.",
            priority=TicketPriorityChoices.HIGH,
            status=TicketStatusChoices.IN_PROGRESS,
            assigned_to=owner,
            created_by=owner,
        )
        TicketMessage.objects.create(
            ticket=tkt,
            sender=owner,
            body="Investigating batch chunk size and timeout threshold.",
            is_internal=True,
        )

        Notification.objects.create(
            recipient=owner,
            title="Invoice overdue: Meridian Logistics",
            message=f"{inv_overdue.invoice_number} (₹{inv_overdue.balance_due}) is past due date.",
            notification_type=NotificationTypeChoices.INVOICE_DUE,
            related_entity_type="Invoice",
            related_entity_id=str(inv_overdue.id),
        )

        self.stdout.write(self.style.SUCCESS("Seeded Growwera CRM demo data successfully."))

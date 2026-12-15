from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.customers.models import Customer
from apps.tasks.models import Task
from apps.users.models import UserRoleChoices

User = get_user_model()


@pytest.mark.django_db
def test_project_template_tasks_and_deliverable_flow():
    owner = User.objects.create_user(
        email="owner@growwera.test",
        full_name="Owner",
        password="StrongPassword123!",
        role=UserRoleChoices.OWNER,
    )
    client = APIClient()
    client.force_authenticate(user=owner)

    customer = Customer.objects.create(name="Beta Corp")

    tmpl_res = client.post(
        "/api/v1/projects/templates/",
        {
            "name": "Website Development",
            "project_type": "Web",
            "default_budget": "100000.00",
            "tasks_input": [
                {"milestone_title": "Discovery", "title": "Wireframes", "order": 1},
                {"milestone_title": "Build", "title": "Frontend & Backend", "order": 2},
            ],
        },
        format="json",
    )
    assert tmpl_res.status_code == 201
    tmpl_id = tmpl_res.json()["id"]

    preview_res = client.get(f"/api/v1/projects/templates/{tmpl_id}/preview/")
    assert preview_res.status_code == 200
    assert len(preview_res.json()["milestones"]) == 2

    proj_res = client.post(
        "/api/v1/projects/",
        {"name": "Beta Website", "customer": str(customer.id)},
        format="json",
    )
    assert proj_res.status_code == 201
    proj_id = proj_res.json()["id"]

    # Confirm=False must be rejected
    unconfirmed = client.post(
        f"/api/v1/projects/{proj_id}/apply-template/",
        {"template_id": tmpl_id, "confirm": False},
        format="json",
    )
    assert unconfirmed.status_code == 400

    # Confirm=True creates milestones & tasks
    applied = client.post(
        f"/api/v1/projects/{proj_id}/apply-template/",
        {"template_id": tmpl_id, "confirm": True},
        format="json",
    )
    assert applied.status_code == 200
    assert len(applied.json()["milestones"]) == 2
    assert Task.objects.filter(project_id=proj_id).count() == 2

    # Duplicate application rejected
    dup_apply = client.post(
        f"/api/v1/projects/{proj_id}/apply-template/",
        {"template_id": tmpl_id, "confirm": True},
        format="json",
    )
    assert dup_apply.status_code == 400

    # Independent internal task + comment
    ind_task = client.post(
        "/api/v1/tasks/",
        {"title": "Weekly ops review", "priority": "HIGH"},
        format="json",
    )
    assert ind_task.status_code == 201
    task_id = ind_task.json()["id"]
    cmt = client.post(
        f"/api/v1/tasks/{task_id}/comments/",
        {"body": "Prepared agenda"},
        format="json",
    )
    assert cmt.status_code == 201


@pytest.mark.django_db
def test_invoice_issue_partial_payments_and_allocations():
    owner = User.objects.create_user(
        email="owner@growwera.test",
        full_name="Owner",
        password="StrongPassword123!",
        role=UserRoleChoices.OWNER,
    )
    client = APIClient()
    client.force_authenticate(user=owner)

    customer = Customer.objects.create(name="Gamma Ltd")

    inv_res = client.post(
        "/api/v1/finance/invoices/",
        {
            "customer": str(customer.id),
            "items_input": [
                {
                    "description": "SEO Retainer",
                    "quantity": "1.00",
                    "unit_price": "10000.00",
                    "tax_rate_snapshot": "18.00",
                }
            ],
        },
        format="json",
    )
    assert inv_res.status_code == 201
    inv_id = inv_res.json()["id"]
    assert Decimal(inv_res.json()["total_amount"]) == Decimal("11800.00")
    assert Decimal(inv_res.json()["balance_due"]) == Decimal("11800.00")

    issue_res = client.post(f"/api/v1/finance/invoices/{inv_id}/issue/", {}, format="json")
    assert issue_res.status_code == 200
    assert issue_res.json()["status"] == "ISSUED"
    assert len(issue_res.json()["snapshot"]["items"]) == 1

    # Payment 1: 5000.00 partial
    pay1 = client.post(
        "/api/v1/finance/payments/",
        {
            "customer": str(customer.id),
            "amount": "5000.00",
            "payment_date": "2026-12-06",
            "payment_method": "UPI",
        },
        format="json",
    )
    assert pay1.status_code == 201
    alloc1 = client.post(
        f"/api/v1/finance/payments/{pay1.json()['id']}/allocations/",
        {"invoice": inv_id, "amount": "5000.00"},
        format="json",
    )
    assert alloc1.status_code == 201

    inv_mid = client.get(f"/api/v1/finance/invoices/{inv_id}/").json()
    assert inv_mid["status"] == "PARTIALLY_PAID"
    assert Decimal(inv_mid["balance_due"]) == Decimal("6800.00")

    # Payment 2: 6800.00 settles remaining balance
    pay2 = client.post(
        "/api/v1/finance/payments/",
        {
            "customer": str(customer.id),
            "amount": "7000.00",
            "payment_date": "2026-12-06",
            "payment_method": "BANK_TRANSFER",
        },
        format="json",
    )
    assert pay2.status_code == 201

    # Over-allocation rejected
    over_alloc = client.post(
        f"/api/v1/finance/payments/{pay2.json()['id']}/allocations/",
        {"invoice": inv_id, "amount": "7000.00"},
        format="json",
    )
    assert over_alloc.status_code == 400

    alloc2 = client.post(
        f"/api/v1/finance/payments/{pay2.json()['id']}/allocations/",
        {"invoice": inv_id, "amount": "6800.00"},
        format="json",
    )
    assert alloc2.status_code == 201

    inv_paid = client.get(f"/api/v1/finance/invoices/{inv_id}/").json()
    assert inv_paid["status"] == "PAID"
    assert Decimal(inv_paid["balance_due"]) == Decimal("0.00")

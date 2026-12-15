from decimal import Decimal
import pyotp
import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APIClient

from apps.notifications.tasks import generate_due_reminders
from apps.users.models import UserRoleChoices

User = get_user_model()


@pytest.mark.django_db
def test_employees_documents_notifications_dashboard_reports_and_graphql():
    owner = User.objects.create_user(
        email="owner@growwera.test",
        full_name="Owner",
        password="StrongPassword123!",
        role=UserRoleChoices.OWNER,
    )
    admin = User.objects.create_user(
        email="admin@growwera.test",
        full_name="Admin",
        password="StrongPassword123!",
        role=UserRoleChoices.ADMIN,
    )

    client = APIClient()
    client.force_authenticate(user=owner)

    # 1. Employee creation does NOT auto-create a User account
    dept = client.post("/api/v1/employees/departments/", {"name": "Engineering"}, format="json")
    assert dept.status_code == 201
    emp = client.post(
        "/api/v1/employees/",
        {
            "employee_code": "EMP-001",
            "first_name": "Riya",
            "last_name": "Verma",
            "email": "riya@agency.in",
            "department": dept.json()["id"],
            "designation": "Senior Developer",
        },
        format="json",
    )
    assert emp.status_code == 201
    assert emp.json()["user"] is None
    assert not User.objects.filter(email="riya@agency.in").exists()

    # Salary restricted from unprivileged ADMIN
    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)
    sal_denied = admin_client.get("/api/v1/employees/salaries/")
    assert sal_denied.status_code == 403

    sal_ok = client.post(
        "/api/v1/employees/salaries/",
        {"employee": emp.json()["id"], "base_salary": "85000.00", "effective_from": "2026-12-01"},
        format="json",
    )
    assert sal_ok.status_code == 201

    # 2. Document upload & authorized download
    uploaded = SimpleUploadedFile("brief.txt", b"Project brief content", content_type="text/plain")
    doc_res = client.post("/api/v1/documents/", {"file": uploaded}, format="multipart")
    assert doc_res.status_code == 201
    doc_id = doc_res.json()["id"]

    dl_denied = admin_client.get(f"/api/v1/documents/{doc_id}/download/")
    assert dl_denied.status_code == 403
    dl_ok = client.get(f"/api/v1/documents/{doc_id}/download/")
    assert dl_ok.status_code == 200
    assert dl_ok.content == b"Project brief content"

    # 3. Full Lead -> Customer -> Invoice -> Partial Payment -> Dashboard & GraphQL
    lead = client.post(
        "/api/v1/leads/",
        {
            "name": "Kiran Patel",
            "company_name": "Patel Ventures",
            "email": "kiran@patel.in",
            "follow_up_date": str(timezone.localdate()),
        },
        format="json",
    ).json()
    conv = client.post(f"/api/v1/leads/{lead['id']}/convert/", {}, format="json").json()
    cust_id = conv["customer"]

    inv = client.post(
        "/api/v1/finance/invoices/",
        {
            "customer": cust_id,
            "items_input": [{"description": "Retainer", "unit_price": "20000.00", "tax_rate_snapshot": "18.00"}],
        },
        format="json",
    ).json()
    client.post(f"/api/v1/finance/invoices/{inv['id']}/issue/", {}, format="json")
    pay = client.post(
        "/api/v1/finance/payments/",
        {"customer": cust_id, "amount": "10000.00", "payment_date": str(timezone.localdate())},
        format="json",
    ).json()
    client.post(
        f"/api/v1/finance/payments/{pay['id']}/allocations/",
        {"invoice": inv["id"], "amount": "10000.00"},
        format="json",
    )

    # 4. Celery idempotent reminder task
    res_task_1 = generate_due_reminders()
    res_task_2 = generate_due_reminders()
    assert res_task_1["created"] >= 1
    assert res_task_2["created"] == 0  # idempotent!

    # 5. Dashboard REST & GraphQL + Reports CSV
    dash = client.get("/api/v1/dashboard/overview/").json()
    assert Decimal(dash["invoiced_revenue"]) == Decimal("23600.00")
    assert Decimal(dash["received_payments"]) == Decimal("10000.00")
    assert Decimal(dash["outstanding_payments"]) == Decimal("13600.00")

    secret = pyotp.random_base32()
    owner.totp_secret = secret
    owner.totp_enabled = True
    owner.save(update_fields=["totp_secret", "totp_enabled"])

    login_res = client.post(
        "/api/v1/auth/login/",
        {"email": "owner@growwera.test", "password": "StrongPassword123!"},
        format="json",
    )
    challenge = login_res.json()["challenge_token"]
    verify_res = client.post(
        "/api/v1/auth/totp/verify-login/",
        {"challenge_token": challenge, "code": pyotp.TOTP(secret).now()},
        format="json",
    )
    access_token = verify_res.json()["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    gql_res = client.post(
        "/graphql/",
        {
            "query": """
            query($cid: ID!) {
              dashboardOverview { activeCustomers invoicedRevenue outstandingPayments }
              customer(id: $cid) { id name invoices { invoiceNumber balanceDue } }
            }
            """,
            "variables": {"cid": cust_id},
        },
        format="json",
    )
    assert gql_res.status_code == 200
    gql_data = gql_res.json()["data"]
    assert gql_data["dashboardOverview"]["invoicedRevenue"] == "23600.00"
    assert gql_data["customer"]["invoices"][0]["balanceDue"] == "13600.00"

    rep_csv = client.get("/api/v1/reports/outstanding-payments/?export=csv")
    assert rep_csv.status_code == 200
    assert "text/csv" in rep_csv["Content-Type"]

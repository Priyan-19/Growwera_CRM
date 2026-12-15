from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.company.models import TaxRate
from apps.leads.models import LeadConversion
from apps.sales.models import Contract
from apps.services.models import CustomerService
from apps.users.models import UserRoleChoices

User = get_user_model()


@pytest.mark.django_db
def test_lead_to_customer_deal_quotation_proposal_and_service_flow():
    owner = User.objects.create_user(
        email="owner@growwera.test",
        full_name="Owner",
        password="StrongPassword123!",
        role=UserRoleChoices.OWNER,
    )
    client = APIClient()
    client.force_authenticate(user=owner)

    # 1. Create Service Category & Service Catalog item
    cat_res = client.post("/api/v1/services/categories/", {"name": "Web Development"}, format="json")
    assert cat_res.status_code == 201
    svc_res = client.post(
        "/api/v1/services/",
        {
            "category": cat_res.json()["id"],
            "name": "Corporate Website",
            "default_price": "50000.00",
            "billing_type": "ONE_TIME",
        },
        format="json",
    )
    assert svc_res.status_code == 201
    svc_id = svc_res.json()["id"]

    # 2. Create Lead + Duplicate Check
    lead_res = client.post(
        "/api/v1/leads/",
        {
            "name": "Aarav Sharma",
            "company_name": "Acme India Pvt Ltd",
            "email": "aarav@acme.in",
            "phone": "+91-9876543210",
            "interested_service_ids": [svc_id],
            "expected_budget": "60000.00",
            "status": "QUALIFIED",
        },
        format="json",
    )
    assert lead_res.status_code == 201
    lead_id = lead_res.json()["id"]

    dup_res = client.get("/api/v1/leads/duplicates/?email=aarav@acme.in")
    assert dup_res.status_code == 200
    assert len(dup_res.json()) == 1

    # 3. Create Deal on Lead
    deal_res = client.post(
        "/api/v1/sales/deals/",
        {"title": "Acme Website Redesign", "lead": lead_id, "expected_value": "50000.00"},
        format="json",
    )
    assert deal_res.status_code == 201
    deal_id = deal_res.json()["id"]

    # 4. Create TaxRate + Quotation (preserving historical snapshot)
    tax = TaxRate.objects.create(name="GST 18%", rate=Decimal("18.00"), tax_type="GST")
    qt_res = client.post(
        "/api/v1/sales/quotations/",
        {
            "deal": deal_id,
            "items_input": [
                {
                    "service": svc_id,
                    "quantity": "1.00",
                    "unit_price": "50000.00",
                    "discount_amount": "5000.00",
                    "tax_rate": str(tax.id),
                }
            ],
        },
        format="json",
    )
    assert qt_res.status_code == 201
    assert Decimal(qt_res.json()["subtotal"]) == Decimal("50000.00")
    assert Decimal(qt_res.json()["discount_amount"]) == Decimal("5000.00")
    assert Decimal(qt_res.json()["tax_amount"]) == Decimal("8100.00")
    assert Decimal(qt_res.json()["total_amount"]) == Decimal("53100.00")

    # 5. Convert Lead -> Customer + Contact (idempotent)
    conv_res = client.post(f"/api/v1/leads/{lead_id}/convert/", {}, format="json")
    assert conv_res.status_code == 201
    customer_id = conv_res.json()["customer"]
    assert LeadConversion.objects.filter(lead_id=lead_id).count() == 1

    # Duplicate conversion rejected
    conv_dup = client.post(f"/api/v1/leads/{lead_id}/convert/", {}, format="json")
    assert conv_dup.status_code == 400

    # 6. Create Proposal & Accept -> Won Deal + Contract + CustomerService
    prop_res = client.post(
        "/api/v1/sales/proposals/",
        {
            "deal": deal_id,
            "quotation": qt_res.json()["id"],
            "title": "Acme Website Proposal v1",
            "items_input": [
                {
                    "service": svc_id,
                    "quantity": "1.00",
                    "unit_price": "50000.00",
                    "discount_amount": "5000.00",
                    "tax_rate_snapshot": "18.00",
                }
            ],
        },
        format="json",
    )
    assert prop_res.status_code == 201
    prop_id = prop_res.json()["id"]

    accept_res = client.post(
        f"/api/v1/sales/proposals/{prop_id}/accept/",
        {"accepted_by_name": "Aarav Sharma", "create_contract": True, "create_services": True},
        format="json",
    )
    assert accept_res.status_code == 200
    assert accept_res.json()["status"] == "ACCEPTED"
    assert Contract.objects.filter(customer_id=customer_id, deal_id=deal_id).exists()
    assert CustomerService.objects.filter(customer_id=customer_id, service_id=svc_id).exists()

    # Duplicate acceptance rejected
    accept_dup = client.post(f"/api/v1/sales/proposals/{prop_id}/accept/", {}, format="json")
    assert accept_dup.status_code == 400

from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.audit.models import AuditLog
from apps.users.models import Permission, Role, RolePermission, UserRole, UserRoleChoices

User = get_user_model()


@pytest.mark.django_db
def test_rbac_admin_requires_explicit_permission_for_company_settings():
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

    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)

    # Admin without granted permission cannot update company settings
    res_denied = admin_client.patch(
        "/api/v1/company/settings/",
        {"company_name": "Growwera Digital"},
        format="json",
    )
    assert res_denied.status_code == 403

    # Grant company.manage permission via custom RBAC tables
    perm = Permission.objects.create(code="company.manage", name="Manage Company", module="company")
    role = Role.objects.create(name="Operations Admin")
    RolePermission.objects.create(role=role, permission=perm)
    UserRole.objects.create(user=admin, role=role)

    res_ok = admin_client.patch(
        "/api/v1/company/settings/",
        {"company_name": "Growwera Digital", "gstin": "27AABCU9603R1ZM"},
        format="json",
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["default_currency"] == "INR"
    assert res_ok.json()["timezone"] == "Asia/Kolkata"
    assert res_ok.json()["country"] == "India"
    assert res_ok.json()["company_name"] == "Growwera Digital"

    # Audit log recorded
    assert AuditLog.objects.filter(action="COMPANY_SETTINGS_UPDATED", actor=admin).exists()

    # Owner can manage tax rates
    owner_client = APIClient()
    owner_client.force_authenticate(user=owner)
    tax_res = owner_client.post(
        "/api/v1/company/tax-rates/",
        {"name": "GST 18%", "rate": "18.00", "tax_type": "GST", "is_default": True},
        format="json",
    )
    assert tax_res.status_code == 201
    assert Decimal(tax_res.json()["rate"]) == Decimal("18.00")


@pytest.mark.django_db
def test_change_password_and_audit_log():
    client = APIClient()
    user = User.objects.create_user(
        email="owner@growwera.test",
        full_name="Owner",
        password="OldPassword123!",
        role=UserRoleChoices.OWNER,
    )
    client.force_authenticate(user=user)

    res = client.post(
        "/api/v1/auth/change-password/",
        {"current_password": "OldPassword123!", "new_password": "NewStrongPassword123!"},
        format="json",
    )
    assert res.status_code == 200
    user.refresh_from_db()
    assert user.check_password("NewStrongPassword123!")
    assert AuditLog.objects.filter(action="AUTH_PASSWORD_CHANGED", actor=user).exists()

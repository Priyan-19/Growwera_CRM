import pyotp
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.users.models import UserRoleChoices

User = get_user_model()


@pytest.mark.django_db
def test_health_endpoint():
    client = APIClient()
    response = client.get("/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "X-Request-ID" in response.headers


@pytest.mark.django_db
def test_readiness_endpoint():
    client = APIClient()
    response = client.get("/health/ready/", HTTP_X_REQUEST_ID="req-test-123")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok"}
    assert response.headers["X-Request-ID"] == "req-test-123"


@pytest.mark.django_db
def test_custom_exception_handler_handles_django_validation_error():
    from django.core.exceptions import ValidationError as DjangoValidationError
    from common.exceptions import custom_exception_handler

    response = custom_exception_handler(DjangoValidationError({"email": ["Invalid"]}), {})
    assert response.status_code == 400
    assert response.json() if hasattr(response, "json") else response.data == {
        "error": {"status_code": 400, "details": {"email": ["Invalid"]}}
    }


@pytest.mark.django_db
def test_openapi_schema_requires_auth_or_serves_valid_schema():
    client = APIClient()
    owner = User.objects.create_user(
        email="owner@growwera.test",
        full_name="Agency Owner",
        password="StrongPassword123!",
        role=UserRoleChoices.OWNER,
    )
    client.force_authenticate(user=owner)
    response = client.get("/api/schema/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_auth_login_me_refresh_and_logout():
    client = APIClient()
    user = User.objects.create_user(
        email="employee@growwera.test",
        full_name="Agency Employee",
        password="StrongPassword123!",
        role=UserRoleChoices.EMPLOYEE,
    )
    assert user.check_password("StrongPassword123!")

    login_res = client.post(
        "/api/v1/auth/login/",
        {"email": "employee@growwera.test", "password": "StrongPassword123!"},
        format="json",
    )
    assert login_res.status_code == 200
    data = login_res.json()
    assert "access" in data
    assert "refresh" not in data
    assert "refresh_token" in login_res.cookies
    assert login_res.cookies["refresh_token"]["httponly"]
    assert data["user"]["email"] == "employee@growwera.test"
    assert data["user"]["role"] == "EMPLOYEE"

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {data['access']}")
    me_res = client.get("/api/v1/auth/me/")
    assert me_res.status_code == 200
    assert me_res.json()["id"] == str(user.id)

    refresh_res = client.post("/api/v1/auth/refresh/", {}, format="json")
    assert refresh_res.status_code == 200
    assert "access" in refresh_res.json()
    rotated_cookie = refresh_res.cookies["refresh_token"].value

    logout_res = client.post("/api/v1/auth/logout/", {}, format="json")
    assert logout_res.status_code == 204

    client.cookies["refresh_token"] = rotated_cookie
    reuse_res = client.post("/api/v1/auth/refresh/", {}, format="json")
    assert reuse_res.status_code == 401


@pytest.mark.django_db
def test_totp_mandatory_for_owner_and_optional_for_employee():
    client = APIClient()
    owner = User.objects.create_user(
        email="owner-totp@growwera.test",
        full_name="Agency Owner",
        password="StrongPassword123!",
        role=UserRoleChoices.OWNER,
    )

    # 1. Owner without TOTP gets totp_setup_required challenge
    res1 = client.post(
        "/api/v1/auth/login/",
        {"email": "owner-totp@growwera.test", "password": "StrongPassword123!"},
        format="json",
    )
    assert res1.status_code == 200
    assert res1.json()["totp_setup_required"] is True
    challenge_token = res1.json()["challenge_token"]

    # 2. Setup TOTP using challenge_token
    setup_res = client.post(
        "/api/v1/auth/totp/setup/",
        {"challenge_token": challenge_token},
        format="json",
    )
    assert setup_res.status_code == 200
    secret = setup_res.json()["secret"]
    assert "<svg" in setup_res.json()["qr_svg"]

    # 3. Confirm TOTP with valid code completes login
    code = pyotp.TOTP(secret).now()
    confirm_res = client.post(
        "/api/v1/auth/totp/confirm/",
        {"challenge_token": challenge_token, "code": code},
        format="json",
    )
    assert confirm_res.status_code == 200
    assert "access" in confirm_res.json()
    assert confirm_res.json()["user"]["totp_enabled"] is True
    owner.refresh_from_db()
    assert owner.totp_enabled is True

    # 4. Owner cannot disable mandatory TOTP
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {confirm_res.json()['access']}")
    disable_owner_res = client.post(
        "/api/v1/auth/totp/disable/",
        {"password": "StrongPassword123!", "code": pyotp.TOTP(secret).now()},
        format="json",
    )
    assert disable_owner_res.status_code == 403

    # 5. Subsequent owner login requires TOTP verification
    login2 = client.post(
        "/api/v1/auth/login/",
        {"email": "owner-totp@growwera.test", "password": "StrongPassword123!"},
        format="json",
    )
    assert login2.status_code == 200
    assert login2.json()["totp_required"] is True
    verify_challenge = login2.json()["challenge_token"]

    bad_verify = client.post(
        "/api/v1/auth/totp/verify-login/",
        {"challenge_token": verify_challenge, "code": "000000"},
        format="json",
    )
    assert bad_verify.status_code == 401

    good_verify = client.post(
        "/api/v1/auth/totp/verify-login/",
        {"challenge_token": verify_challenge, "code": pyotp.TOTP(secret).now()},
        format="json",
    )
    assert good_verify.status_code == 200
    assert "access" in good_verify.json()

    # 6. Employee can optionally enable and disable TOTP
    emp_client = APIClient()
    User.objects.create_user(
        email="emp-totp@growwera.test",
        full_name="Employee User",
        password="StrongPassword123!",
        role=UserRoleChoices.EMPLOYEE,
    )
    emp_login = emp_client.post(
        "/api/v1/auth/login/",
        {"email": "emp-totp@growwera.test", "password": "StrongPassword123!"},
        format="json",
    )
    emp_client.credentials(HTTP_AUTHORIZATION=f"Bearer {emp_login.json()['access']}")
    emp_setup = emp_client.post("/api/v1/auth/totp/setup/", {}, format="json")
    assert emp_setup.status_code == 200
    emp_secret = emp_setup.json()["secret"]
    emp_confirm = emp_client.post(
        "/api/v1/auth/totp/confirm/",
        {"code": pyotp.TOTP(emp_secret).now()},
        format="json",
    )
    assert emp_confirm.status_code == 200
    assert emp_confirm.json()["user"]["totp_enabled"] is True

    emp_disable = emp_client.post(
        "/api/v1/auth/totp/disable/",
        {"password": "StrongPassword123!", "code": pyotp.TOTP(emp_secret).now()},
        format="json",
    )
    assert emp_disable.status_code == 200
    assert emp_disable.json()["user"]["totp_enabled"] is False


@pytest.mark.django_db
def test_user_management_permissions():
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

    anon_client = APIClient()
    assert anon_client.get("/api/v1/users/").status_code == 401

    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)
    assert admin_client.get("/api/v1/users/").status_code == 200
    create_denied = admin_client.post(
        "/api/v1/users/",
        {
            "email": "new@growwera.test",
            "full_name": "New Admin",
            "password": "StrongPassword123!",
            "role": "ADMIN",
        },
        format="json",
    )
    assert create_denied.status_code == 403

    create_emp_ok = admin_client.post(
        "/api/v1/users/",
        {
            "email": "emp-by-admin@growwera.test",
            "full_name": "Employee Created By Admin",
            "password": "StrongPassword123!",
            "role": "EMPLOYEE",
        },
        format="json",
    )
    assert create_emp_ok.status_code == 201
    assert create_emp_ok.json()["role"] == "EMPLOYEE"

    owner_client = APIClient()
    owner_client.force_authenticate(user=owner)
    create_ok = owner_client.post(
        "/api/v1/users/",
        {
            "email": "new@growwera.test",
            "full_name": "New Admin",
            "password": "StrongPassword123!",
            "role": "ADMIN",
        },
        format="json",
    )
    assert create_ok.status_code == 201
    created_id = create_ok.json()["id"]

    patch_ok = owner_client.patch(
        f"/api/v1/users/{created_id}/",
        {"is_active": False},
        format="json",
    )
    assert patch_ok.status_code == 200
    assert patch_ok.json()["is_active"] is False

    # Active user cannot be deleted, inactive user can be deleted
    del_active_denied = owner_client.delete(
        f"/api/v1/users/{create_emp_ok.json()['id']}/"
    )
    assert del_active_denied.status_code == 400

    del_inactive_ok = owner_client.delete(f"/api/v1/users/{created_id}/")
    assert del_inactive_ok.status_code == 204
    assert not User.objects.filter(id=created_id).exists()


@pytest.mark.django_db
def test_graphql_requires_authentication():
    client = APIClient()
    res = client.post("/graphql/", {"query": "{ health }"}, format="json")
    assert res.status_code == 200
    body = res.json()
    assert "errors" in body
    assert "Authentication required" in body["errors"][0]["message"]

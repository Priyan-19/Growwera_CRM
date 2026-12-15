from django.urls import path

from .views import (
    ChangePasswordView,
    CsrfCookieView,
    LoginView,
    LogoutView,
    MeView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RefreshView,
    TotpConfirmView,
    TotpDisableView,
    TotpSetupView,
    TotpVerifyLoginView,
)

urlpatterns = [
    path("csrf/", CsrfCookieView.as_view(), name="auth-csrf"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", RefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
    path("password-reset/", PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path("password-reset/confirm/", PasswordResetConfirmView.as_view(), name="auth-password-reset-confirm"),
    path("totp/setup/", TotpSetupView.as_view(), name="auth-totp-setup"),
    path("totp/confirm/", TotpConfirmView.as_view(), name="auth-totp-confirm"),
    path("totp/verify-login/", TotpVerifyLoginView.as_view(), name="auth-totp-verify-login"),
    path("totp/disable/", TotpDisableView.as_view(), name="auth-totp-disable"),
]

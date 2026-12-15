import io

import pyotp
import qrcode
import qrcode.image.svg
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import signing
from django.core.mail import send_mail
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.services import AuditService
from apps.users.serializers import UserSerializer

from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    TotpCodeSerializer,
    TotpDisableSerializer,
    TotpSetupSerializer,
    TotpVerifyLoginSerializer,
)

User = get_user_model()
TOTP_CHALLENGE_SALT = "growwera.totp.challenge"
TOTP_CHALLENGE_MAX_AGE_SECONDS = 300


def _make_totp_challenge(user, purpose: str) -> str:
    return signing.dumps(
        {"uid": str(user.id), "purpose": purpose},
        salt=TOTP_CHALLENGE_SALT,
    )


def _resolve_totp_challenge(token: str, expected_purpose: str):
    try:
        payload = signing.loads(
            token,
            salt=TOTP_CHALLENGE_SALT,
            max_age=TOTP_CHALLENGE_MAX_AGE_SECONDS,
        )
    except signing.BadSignature:
        return None
    if payload.get("purpose") != expected_purpose:
        return None
    return User.objects.filter(id=payload.get("uid"), is_active=True).first()


def _issue_login_response(user, request) -> Response:
    refresh = RefreshToken.for_user(user)
    AuditService.record(
        action="AUTH_LOGIN_SUCCESS",
        entity_type="User",
        entity_id=str(user.id),
        actor=user,
        request=request,
    )
    response = Response(
        {
            "access": str(refresh.access_token),
            "user": UserSerializer(user).data,
        },
        status=status.HTTP_200_OK,
    )
    _set_refresh_cookie(response, str(refresh))
    return response


def _build_totp_qr_svg(otpauth_uri: str) -> str:
    img = qrcode.make(otpauth_uri, image_factory=qrcode.image.svg.SvgPathImage)
    buf = io.BytesIO()
    img.save(buf)
    return buf.getvalue().decode("utf-8")


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    max_age = int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())
    response.set_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        value=refresh_token,
        max_age=max_age,
        httponly=True,
        secure=not settings.DEBUG,
        samesite=settings.REFRESH_COOKIE_SAMESITE,
        path=settings.REFRESH_COOKIE_PATH,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        path=settings.REFRESH_COOKIE_PATH,
        samesite=settings.REFRESH_COOKIE_SAMESITE,
    )


def _revoke_all_user_tokens(user) -> None:
    for token in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=token)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfCookieView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response({"detail": "CSRF cookie set."}, status=status.HTTP_200_OK)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        user = authenticate(request, username=email, password=password)
        if not user or not user.is_active:
            AuditService.record(
                action="AUTH_LOGIN_FAILED",
                entity_type="User",
                actor_email=email,
                changes={"reason": "invalid_credentials_or_inactive"},
                request=request,
            )
            return Response(
                {"detail": "Invalid credentials or inactive account."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if user.totp_enabled:
            return Response(
                {
                    "totp_required": True,
                    "challenge_token": _make_totp_challenge(user, "verify"),
                },
                status=status.HTTP_200_OK,
            )

        if user.totp_required_by_role:
            return Response(
                {
                    "totp_setup_required": True,
                    "challenge_token": _make_totp_challenge(user, "setup"),
                },
                status=status.HTTP_200_OK,
            )

        return _issue_login_response(user, request)


@method_decorator(csrf_protect, name="dispatch")
class RefreshView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        raw_refresh = request.COOKIES.get(settings.REFRESH_COOKIE_NAME) or request.data.get("refresh")
        if not raw_refresh:
            return Response(
                {"detail": "Refresh token not provided."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            old_token = RefreshToken(raw_refresh)
            user_id = old_token.get("user_id")
            user = User.objects.filter(id=user_id, is_active=True).first()
            if not user:
                return Response(
                    {"detail": "Account is inactive or not found."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if settings.SIMPLE_JWT.get("BLACKLIST_AFTER_ROTATION"):
                old_token.blacklist()

            new_refresh = RefreshToken.for_user(user)
            response = Response(
                {"access": str(new_refresh.access_token)},
                status=status.HTTP_200_OK,
            )
            _set_refresh_cookie(response, str(new_refresh))
            return response
        except TokenError:
            response = Response(
                {"detail": "Invalid or expired refresh token."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
            _clear_refresh_cookie(response)
            return response


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        raw_refresh = (
            request.COOKIES.get(settings.REFRESH_COOKIE_NAME)
            or serializer.validated_data.get("refresh")
        )
        if raw_refresh:
            try:
                token = RefreshToken(raw_refresh)
                token.blacklist()
            except TokenError:
                pass

        if getattr(request, "user", None) and request.user.is_authenticated:
            AuditService.record(
                action="AUTH_LOGOUT",
                entity_type="User",
                entity_id=str(request.user.id),
                actor=request.user,
                request=request,
            )
        response = Response(status=status.HTTP_204_NO_CONTENT)
        _clear_refresh_cookie(response)
        return response


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"detail": "Current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        _revoke_all_user_tokens(user)

        AuditService.record(
            action="AUTH_PASSWORD_CHANGED",
            entity_type="User",
            entity_id=str(user.id),
            actor=user,
            request=request,
        )
        response = Response({"detail": "Password updated. Please sign in again."}, status=status.HTTP_200_OK)
        _clear_refresh_cookie(response)
        return response


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_url = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
            send_mail(
                subject="Growwera CRM — Password Reset",
                message=f"Use the following link to reset your password: {reset_url}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
            AuditService.record(
                action="AUTH_PASSWORD_RESET_REQUESTED",
                entity_type="User",
                entity_id=str(user.id),
                actor_email=user.email,
                request=request,
            )
        return Response(
            {"detail": "If an active account exists for that email, a reset link has been sent."},
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            uid = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=uid, is_active=True)
        except Exception:
            return Response({"detail": "Invalid reset token."}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, serializer.validated_data["token"]):
            return Response({"detail": "Invalid or expired reset token."}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        _revoke_all_user_tokens(user)
        AuditService.record(
            action="AUTH_PASSWORD_RESET_CONFIRMED",
            entity_type="User",
            entity_id=str(user.id),
            actor_email=user.email,
            request=request,
        )
        return Response({"detail": "Password has been reset."}, status=status.HTTP_200_OK)


def _resolve_setup_actor(request, challenge_token: str | None):
    if getattr(request, "user", None) and request.user.is_authenticated:
        return request.user, False
    if challenge_token:
        user = _resolve_totp_challenge(challenge_token, "setup")
        if user:
            return user, True
    return None, False


class TotpSetupView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = TotpSetupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, _ = _resolve_setup_actor(request, serializer.validated_data.get("challenge_token"))
        if not user:
            return Response(
                {"detail": "Authentication or valid setup challenge required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if user.totp_enabled:
            return Response(
                {"detail": "Two-factor authentication is already enabled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        secret = pyotp.random_base32()
        user.totp_secret = secret
        user.save(update_fields=["totp_secret", "updated_at"])

        otpauth_uri = pyotp.TOTP(secret).provisioning_uri(
            name=user.email,
            issuer_name="Growwera CRM",
        )
        return Response(
            {
                "secret": secret,
                "otpauth_uri": otpauth_uri,
                "qr_svg": _build_totp_qr_svg(otpauth_uri),
            },
            status=status.HTTP_200_OK,
        )


class TotpConfirmView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = TotpCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, via_challenge = _resolve_setup_actor(
            request,
            serializer.validated_data.get("challenge_token"),
        )
        if not user:
            return Response(
                {"detail": "Authentication or valid setup challenge required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if not user.totp_secret:
            return Response(
                {"detail": "TOTP setup has not been initialized."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not pyotp.TOTP(user.totp_secret).verify(serializer.validated_data["code"], valid_window=1):
            return Response(
                {"detail": "Invalid authenticator code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.totp_enabled = True
        user.save(update_fields=["totp_enabled", "updated_at"])
        AuditService.record(
            action="AUTH_TOTP_ENABLED",
            entity_type="User",
            entity_id=str(user.id),
            actor=user,
            request=request,
        )

        if via_challenge:
            return _issue_login_response(user, request)

        return Response(
            {
                "detail": "Two-factor authentication enabled.",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class TotpVerifyLoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = TotpVerifyLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = _resolve_totp_challenge(serializer.validated_data["challenge_token"], "verify")
        if not user or not user.totp_enabled or not user.totp_secret:
            return Response(
                {"detail": "Invalid or expired authentication challenge."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not pyotp.TOTP(user.totp_secret).verify(serializer.validated_data["code"], valid_window=1):
            AuditService.record(
                action="AUTH_TOTP_FAILED",
                entity_type="User",
                entity_id=str(user.id),
                actor=user,
                request=request,
            )
            return Response(
                {"detail": "Invalid authenticator code."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        return _issue_login_response(user, request)


class TotpDisableView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        if user.totp_required_by_role:
            return Response(
                {"detail": "Two-factor authentication is mandatory for Owner and Admin accounts."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not user.totp_enabled:
            return Response(
                {"detail": "Two-factor authentication is not enabled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = TotpDisableSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not user.check_password(serializer.validated_data["password"]):
            return Response(
                {"detail": "Current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not pyotp.TOTP(user.totp_secret).verify(serializer.validated_data["code"], valid_window=1):
            return Response(
                {"detail": "Invalid authenticator code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.totp_enabled = False
        user.totp_secret = ""
        user.save(update_fields=["totp_enabled", "totp_secret", "updated_at"])
        AuditService.record(
            action="AUTH_TOTP_DISABLED",
            entity_type="User",
            entity_id=str(user.id),
            actor=user,
            request=request,
        )
        return Response(
            {
                "detail": "Two-factor authentication disabled.",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )

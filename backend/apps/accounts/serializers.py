from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False, allow_blank=True)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=10)

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value


class TotpCodeSerializer(serializers.Serializer):
    code = serializers.RegexField(regex=r"^\d{6}$", error_messages={"invalid": "Enter a 6-digit authenticator code."})
    challenge_token = serializers.CharField(required=False, allow_blank=True)


class TotpSetupSerializer(serializers.Serializer):
    challenge_token = serializers.CharField(required=False, allow_blank=True)


class TotpVerifyLoginSerializer(serializers.Serializer):
    challenge_token = serializers.CharField()
    code = serializers.RegexField(regex=r"^\d{6}$", error_messages={"invalid": "Enter a 6-digit authenticator code."})


class TotpDisableSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)
    code = serializers.RegexField(regex=r"^\d{6}$", error_messages={"invalid": "Enter a 6-digit authenticator code."})


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=10)

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value


class TotpCodeSerializer(serializers.Serializer):
    code = serializers.RegexField(regex=r"^\d{6}$", error_messages={"invalid": "Enter a 6-digit authenticator code."})
    challenge_token = serializers.CharField(required=False, allow_blank=True)


class TotpSetupSerializer(serializers.Serializer):
    challenge_token = serializers.CharField(required=False, allow_blank=True)


class TotpVerifyLoginSerializer(serializers.Serializer):
    challenge_token = serializers.CharField()
    code = serializers.RegexField(regex=r"^\d{6}$", error_messages={"invalid": "Enter a 6-digit authenticator code."})


class TotpDisableSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)
    code = serializers.RegexField(regex=r"^\d{6}$", error_messages={"invalid": "Enter a 6-digit authenticator code."})

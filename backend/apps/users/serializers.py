from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from common.permissions import PermissionService

from .models import Permission, Role, UserRoleChoices

User = get_user_model()


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ("id", "code", "name", "module", "description")


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.ListField(
        child=serializers.UUIDField(), write_only=True, required=False
    )

    class Meta:
        model = Role
        fields = ("id", "name", "description", "permissions", "permission_ids", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class UserSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()
    role_ids = serializers.SerializerMethodField()
    totp_required = serializers.BooleanField(source="totp_required_by_role", read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "full_name",
            "role",
            "is_active",
            "totp_enabled",
            "totp_required",
            "permissions",
            "role_ids",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "totp_enabled", "totp_required", "created_at", "updated_at")

    def get_permissions(self, obj) -> list[str]:
        return sorted(PermissionService.get_user_permission_codes(obj))

    def get_role_ids(self, obj) -> list[str]:
        return [str(rid) for rid in obj.assigned_roles.values_list("role_id", flat=True)]


class UserCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=255)
    password = serializers.CharField(write_only=True, min_length=10)
    role = serializers.ChoiceField(choices=UserRoleChoices.choices, default=UserRoleChoices.ADMIN)

    def validate_email(self, value: str) -> str:
        normalized = User.objects.normalize_email(value)
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return normalized

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value


class UserUpdateSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=255, required=False)
    role = serializers.ChoiceField(choices=UserRoleChoices.choices, required=False)
    is_active = serializers.BooleanField(required=False)


class UserRolesAssignSerializer(serializers.Serializer):
    role_ids = serializers.ListField(child=serializers.UUIDField())

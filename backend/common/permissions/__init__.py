from rest_framework.permissions import BasePermission


class PermissionService:
    """Centralized RBAC evaluator shared by REST and GraphQL."""

    @staticmethod
    def get_user_permission_codes(user) -> set[str]:
        if not (user and user.is_authenticated and user.is_active):
            return set()
        if getattr(user, "role", None) == "OWNER":
            return {"*"}
        from apps.users.models import Permission

        return set(
            Permission.objects.filter(
                roles__assigned_users__user=user,
            ).values_list("code", flat=True)
        )

    @staticmethod
    def has_permission(user, perm_code: str) -> bool:
        if not (user and user.is_authenticated and user.is_active):
            return False
        if getattr(user, "role", None) == "OWNER":
            return True
        codes = PermissionService.get_user_permission_codes(user)
        return "*" in codes or perm_code in codes


class IsOwner(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and getattr(user, "role", None) == "OWNER"
        )


class IsOwnerOrAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and getattr(user, "role", None) in ("OWNER", "ADMIN")
        )


def HasModulePermission(perm_code: str):
    """Factory returning a DRF BasePermission class enforcing `perm_code`."""

    class _ModulePermission(BasePermission):
        def has_permission(self, request, view):
            return PermissionService.has_permission(request.user, perm_code)

    _ModulePermission.__name__ = f"HasPermission_{perm_code.replace('.', '_')}"
    return _ModulePermission


def require_graphql_permission(info, perm_code: str | None = None):
    user = info.context.request.user
    if not user or not user.is_authenticated or not user.is_active:
        raise PermissionError("Authentication required.")
    if perm_code and not PermissionService.has_permission(user, perm_code):
        raise PermissionError(f"Missing required permission: {perm_code}")
    return user

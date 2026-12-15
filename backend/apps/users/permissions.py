from rest_framework.permissions import BasePermission


class CanManageUsers(BasePermission):
    """OWNER can manage all users; ADMIN can view all users and create/manage EMPLOYEE users."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_active):
            return False
        if user.role == "OWNER":
            return True
        if user.role == "ADMIN":
            if request.method in ("GET", "HEAD", "OPTIONS"):
                return True
            if request.method == "POST":
                return request.data.get("role", "EMPLOYEE") == "EMPLOYEE"
            if request.method in ("PATCH", "PUT", "DELETE"):
                return True
        return False

    def has_object_permission(self, request, view, obj):
        if request.user.role == "OWNER":
            return True
        if request.user.role == "ADMIN":
            if request.method in ("GET", "HEAD", "OPTIONS"):
                return True
            if request.method == "DELETE":
                return obj.role == "EMPLOYEE"
            return obj.role == "EMPLOYEE" and request.data.get("role", "EMPLOYEE") == "EMPLOYEE"
        return False

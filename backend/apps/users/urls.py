from django.urls import path

from .views import (
    PermissionListView,
    RoleDetailUpdateView,
    RoleListCreateView,
    UserAssignRolesView,
    UserDetailUpdateView,
    UserListCreateView,
)

urlpatterns = [
    path("", UserListCreateView.as_view(), name="user-list-create"),
    path("permissions/", PermissionListView.as_view(), name="permission-list"),
    path("roles/", RoleListCreateView.as_view(), name="role-list-create"),
    path("roles/<uuid:pk>/", RoleDetailUpdateView.as_view(), name="role-detail-update"),
    path("<uuid:pk>/", UserDetailUpdateView.as_view(), name="user-detail-update"),
    path("<uuid:pk>/roles/", UserAssignRolesView.as_view(), name="user-assign-roles"),
]

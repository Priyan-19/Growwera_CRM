from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasModulePermission, IsOwner

from .models import Permission, Role
from .permissions import CanManageUsers
from .serializers import (
    PermissionSerializer,
    RoleSerializer,
    UserCreateSerializer,
    UserRolesAssignSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from .services import UserService

User = get_user_model()


class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.prefetch_related("assigned_roles").order_by("-created_at")
    permission_classes = [CanManageUsers]
    search_fields = ["email", "full_name"]
    filterset_fields = ["role", "is_active"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return UserCreateSerializer
        return UserSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = UserService.create_user(
            **serializer.validated_data,
            actor=request.user,
            request=request,
        )
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class UserDetailUpdateView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.prefetch_related("assigned_roles").all()
    permission_classes = [CanManageUsers]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return UserUpdateSerializer
        return UserSerializer

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        user = UserService.update_user(
            instance,
            actor=request.user,
            request=request,
            **serializer.validated_data,
        )
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        UserService.delete_user(instance, actor=request.user, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserAssignRolesView(APIView):
    permission_classes = [IsOwner]

    def put(self, request, pk):
        user = generics.get_object_or_404(User, pk=pk)
        serializer = UserRolesAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        UserService.set_user_roles(
            user,
            role_ids=serializer.validated_data["role_ids"],
            actor=request.user,
            request=request,
        )
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        UserService.delete_user(instance, actor=request.user, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PermissionListView(generics.ListAPIView):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [HasModulePermission("users.manage_roles")]
    pagination_class = None


class RoleListCreateView(generics.ListCreateAPIView):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [HasModulePermission("users.manage_roles")]
    pagination_class = None

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role = UserService.create_role(
            name=serializer.validated_data["name"],
            description=serializer.validated_data.get("description", ""),
            permission_ids=serializer.validated_data.get("permission_ids"),
            actor=request.user,
            request=request,
        )
        return Response(RoleSerializer(role).data, status=status.HTTP_201_CREATED)


class RoleDetailUpdateView(generics.RetrieveUpdateAPIView):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [HasModulePermission("users.manage_roles")]
    http_method_names = ["get", "patch", "head", "options"]

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        role = UserService.update_role(
            instance,
            name=serializer.validated_data.get("name"),
            description=serializer.validated_data.get("description"),
            permission_ids=serializer.validated_data.get("permission_ids"),
            actor=request.user,
            request=request,
        )
        return Response(RoleSerializer(role).data, status=status.HTTP_200_OK)

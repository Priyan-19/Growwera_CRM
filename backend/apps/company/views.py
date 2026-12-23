from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService
from apps.users.models import User
from common.permissions import HasModulePermission, IsOwner

from .models import AppPlatformChoices, AppRelease, TaxRate
from .serializers import AppReleaseSerializer, CompanySettingsSerializer, TaxRateSerializer
from .services import CompanyService


class CompanySettingsView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.IsAuthenticated()]
        return [HasModulePermission("company.manage")()]

    def get(self, request):
        obj = CompanyService.get_settings()
        return Response(CompanySettingsSerializer(obj).data, status=status.HTTP_200_OK)

    def patch(self, request):
        obj = CompanyService.get_settings()
        serializer = CompanySettingsSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = CompanyService.update_settings(
            actor=request.user,
            request=request,
            **serializer.validated_data,
        )
        return Response(CompanySettingsSerializer(updated).data, status=status.HTTP_200_OK)


class TaxRateListCreateView(generics.ListCreateAPIView):
    queryset = TaxRate.objects.filter(is_archived=False)
    serializer_class = TaxRateSerializer
    filterset_fields = ["tax_type", "is_active", "is_default"]
    search_fields = ["name"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.IsAuthenticated()]
        return [HasModulePermission("company.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tax_rate = CompanyService.create_tax_rate(
            actor=request.user,
            request=request,
            **serializer.validated_data,
        )
        return Response(TaxRateSerializer(tax_rate).data, status=status.HTTP_201_CREATED)


class TaxRateDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TaxRate.objects.filter(is_archived=False)
    serializer_class = TaxRateSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.IsAuthenticated()]
        return [HasModulePermission("company.manage")()]

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = CompanyService.update_tax_rate(
            instance,
            actor=request.user,
            request=request,
            **serializer.validated_data,
        )
        return Response(TaxRateSerializer(updated).data, status=status.HTTP_200_OK)

    def perform_destroy(self, instance):
        CompanyService.archive_tax_rate(
            instance,
            actor=self.request.user,
            request=self.request,
        )


class AppVersionView(APIView):
    """Public GET for mobile version check; Owner/Admin PATCH to publish a new release."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [(IsOwner | HasModulePermission("company.manage"))()]

    def get(self, request):
        platform = request.query_params.get("platform", AppPlatformChoices.ANDROID).lower()
        if platform not in (AppPlatformChoices.ANDROID, AppPlatformChoices.IOS):
            platform = AppPlatformChoices.ANDROID
        release = AppRelease.objects.filter(platform=platform, is_active=True).first()
        if not release:
            return Response(
                {
                    "platform": platform,
                    "latest_version": "1.0.0",
                    "latest_build": 1,
                    "min_supported_build": 1,
                    "force_update": False,
                    "download_url": "",
                    "release_notes": "",
                    "is_active": True,
                },
                status=status.HTTP_200_OK,
            )
        return Response(AppReleaseSerializer(release).data, status=status.HTTP_200_OK)

    def patch(self, request):
        platform = str(request.data.get("platform", AppPlatformChoices.ANDROID)).lower()
        if platform not in (AppPlatformChoices.ANDROID, AppPlatformChoices.IOS):
            return Response({"detail": "Platform must be android or ios."}, status=status.HTTP_400_BAD_REQUEST)
        release, _ = AppRelease.objects.get_or_create(platform=platform)
        serializer = AppReleaseSerializer(release, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()

        if request.data.get("notify_users"):
            users = User.objects.filter(is_active=True)
            NotificationService.notify_many(
                users,
                title=f"App update available: v{updated.latest_version}",
                message=updated.release_notes or f"A new Growwera CRM ({updated.platform}) update is available.",
                notification_type=NotificationTypeChoices.SYSTEM,
                related_entity_type="AppRelease",
                related_entity_id=str(updated.id),
                actor=request.user,
            )
        return Response(AppReleaseSerializer(updated).data, status=status.HTTP_200_OK)

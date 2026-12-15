from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasModulePermission

from .models import TaxRate
from .serializers import CompanySettingsSerializer, TaxRateSerializer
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

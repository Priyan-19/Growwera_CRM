from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasModulePermission

from .models import CustomerService, Service, ServiceCategory
from .serializers import (
    CustomerServiceSerializer,
    ServiceCategorySerializer,
    ServiceSerializer,
)
from .services import ServiceCatalogService


class ServiceCategoryListCreateView(generics.ListCreateAPIView):
    queryset = ServiceCategory.objects.filter(is_archived=False)
    serializer_class = ServiceCategorySerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("services.view")()]
        return [HasModulePermission("services.manage")()]


class ServiceListCreateView(generics.ListCreateAPIView):
    queryset = Service.objects.filter(is_archived=False).select_related("category")
    serializer_class = ServiceSerializer
    filterset_fields = ["category", "billing_type", "is_active"]
    search_fields = ["name", "description"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("services.view")()]
        return [HasModulePermission("services.manage")()]


class ServiceDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Service.objects.filter(is_archived=False).select_related("category")
    serializer_class = ServiceSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("services.view")()]
        return [HasModulePermission("services.manage")()]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active", "updated_at"])
        instance.archive()


class CustomerServiceListCreateView(generics.ListCreateAPIView):
    queryset = CustomerService.objects.filter(is_archived=False).select_related(
        "customer", "service", "deal", "subscription"
    )
    serializer_class = CustomerServiceSerializer
    filterset_fields = ["customer", "service", "status", "billing_type"]
    search_fields = ["service_name_snapshot", "customer__name"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("services.view")()]
        return [HasModulePermission("services.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cs = ServiceCatalogService.create_customer_service(
            actor=request.user, request=request, **serializer.validated_data
        )
        return Response(CustomerServiceSerializer(cs).data, status=status.HTTP_201_CREATED)


class CustomerServiceDetailView(generics.RetrieveUpdateAPIView):
    queryset = CustomerService.objects.filter(is_archived=False).select_related(
        "customer", "service", "deal", "subscription"
    )
    serializer_class = CustomerServiceSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("services.view")()]
        return [HasModulePermission("services.manage")()]


class CustomerServiceActivateView(APIView):
    permission_classes = [HasModulePermission("services.manage")]

    def post(self, request, pk):
        cs = generics.get_object_or_404(CustomerService, pk=pk, is_archived=False)
        updated = ServiceCatalogService.activate_customer_service(
            cs, actor=request.user, request=request
        )
        return Response(CustomerServiceSerializer(updated).data, status=status.HTTP_200_OK)


class CustomerServiceCancelView(APIView):
    permission_classes = [HasModulePermission("services.manage")]

    def post(self, request, pk):
        cs = generics.get_object_or_404(CustomerService, pk=pk, is_archived=False)
        updated = ServiceCatalogService.cancel_customer_service(
            cs, actor=request.user, request=request
        )
        return Response(CustomerServiceSerializer(updated).data, status=status.HTTP_200_OK)

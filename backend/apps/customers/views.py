from rest_framework import generics, status
from rest_framework.response import Response

from common.permissions import HasModulePermission

from .models import Customer, CustomerAddress
from .serializers import CustomerAddressSerializer, CustomerSerializer
from .services import CustomerMgmtService


class CustomerListCreateView(generics.ListCreateAPIView):
    queryset = Customer.objects.filter(is_archived=False).prefetch_related("addresses")
    serializer_class = CustomerSerializer
    search_fields = ["name", "email", "phone", "gstin", "industry"]
    filterset_fields = ["customer_type", "status", "account_manager"]
    ordering_fields = ["name", "created_at"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("customers.view")()]
        return [HasModulePermission("customers.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerMgmtService.create_customer(
            actor=request.user, request=request, **serializer.validated_data
        )
        return Response(CustomerSerializer(customer).data, status=status.HTTP_201_CREATED)


class CustomerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Customer.objects.filter(is_archived=False).prefetch_related("addresses")
    serializer_class = CustomerSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("customers.view")()]
        return [HasModulePermission("customers.manage")()]

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        customer = CustomerMgmtService.update_customer(
            instance, actor=request.user, request=request, **serializer.validated_data
        )
        return Response(CustomerSerializer(customer).data, status=status.HTTP_200_OK)

    def perform_destroy(self, instance):
        CustomerMgmtService.archive_customer(
            instance, actor=self.request.user, request=self.request
        )


class CustomerAddressListCreateView(generics.ListCreateAPIView):
    serializer_class = CustomerAddressSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("customers.view")()]
        return [HasModulePermission("customers.manage")()]

    def get_queryset(self):
        return CustomerAddress.objects.filter(customer_id=self.kwargs["customer_id"])

    def create(self, request, *args, **kwargs):
        customer = generics.get_object_or_404(
            Customer, pk=self.kwargs["customer_id"], is_archived=False
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        addr = CustomerMgmtService.add_address(customer, **serializer.validated_data)
        return Response(CustomerAddressSerializer(addr).data, status=status.HTTP_201_CREATED)

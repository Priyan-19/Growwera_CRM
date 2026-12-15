from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasModulePermission

from .models import Lead, LeadSource
from .serializers import (
    LeadConversionSerializer,
    LeadConvertSerializer,
    LeadSerializer,
    LeadSourceSerializer,
)
from .services import LeadManagementService


class LeadSourceListCreateView(generics.ListCreateAPIView):
    queryset = LeadSource.objects.all()
    serializer_class = LeadSourceSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("leads.view")()]
        return [HasModulePermission("leads.manage")()]


class LeadListCreateView(generics.ListCreateAPIView):
    queryset = (
        Lead.objects.filter(is_archived=False)
        .select_related("source", "assigned_to", "converted_customer")
        .prefetch_related("interested_services")
    )
    serializer_class = LeadSerializer
    search_fields = ["name", "company_name", "email", "phone", "industry", "location"]
    filterset_fields = ["status", "priority", "source", "assigned_to"]
    ordering_fields = ["created_at", "follow_up_date", "expected_budget", "priority"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("leads.view")()]
        return [HasModulePermission("leads.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        service_ids = data.pop("interested_service_ids", None)
        lead = LeadManagementService.create_lead(
            interested_service_ids=service_ids,
            actor=request.user,
            request=request,
            **data,
        )
        return Response(LeadSerializer(lead).data, status=status.HTTP_201_CREATED)


class LeadDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = (
        Lead.objects.filter(is_archived=False)
        .select_related("source", "assigned_to", "converted_customer")
        .prefetch_related("interested_services")
    )
    serializer_class = LeadSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("leads.view")()]
        return [HasModulePermission("leads.manage")()]

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        service_ids = data.pop("interested_service_ids", None)
        lead = LeadManagementService.update_lead(
            instance,
            interested_service_ids=service_ids,
            actor=request.user,
            request=request,
            **data,
        )
        return Response(LeadSerializer(lead).data, status=status.HTTP_200_OK)

    def perform_destroy(self, instance):
        instance.archive()


class LeadConvertView(APIView):
    permission_classes = [HasModulePermission("leads.convert")]

    def post(self, request, pk):
        serializer = LeadConvertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        conversion = LeadManagementService.convert_lead(
            pk,
            actor=request.user,
            customer_id=serializer.validated_data.get("customer_id"),
            notes=serializer.validated_data.get("notes", ""),
            request=request,
        )
        return Response(LeadConversionSerializer(conversion).data, status=status.HTTP_201_CREATED)


class LeadDuplicateCheckView(APIView):
    permission_classes = [HasModulePermission("leads.view")]

    def get(self, request):
        email = request.query_params.get("email", "")
        phone = request.query_params.get("phone", "")
        duplicates = LeadManagementService.find_duplicates(email=email, phone=phone)
        return Response(LeadSerializer(duplicates, many=True).data, status=status.HTTP_200_OK)

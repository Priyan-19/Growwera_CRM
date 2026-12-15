from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.company.models import TaxRate
from apps.services.models import Service
from common.permissions import HasModulePermission

from .models import Contract, Deal, Proposal, Quotation
from .serializers import (
    ContractSerializer,
    DealSerializer,
    ProposalAcceptSerializer,
    ProposalRejectSerializer,
    ProposalSerializer,
    QuotationSerializer,
)
from .services import SalesService


def _resolve_item_refs(items_input: list[dict]) -> list[dict]:
    resolved = []
    for item in items_input:
        entry = dict(item)
        if entry.get("service"):
            entry["service"] = Service.objects.get(pk=entry["service"])
        if entry.get("tax_rate"):
            entry["tax_rate"] = TaxRate.objects.get(pk=entry["tax_rate"])
        resolved.append(entry)
    return resolved


class DealListCreateView(generics.ListCreateAPIView):
    queryset = Deal.objects.filter(is_archived=False).select_related("lead", "customer", "assigned_to")
    serializer_class = DealSerializer
    filterset_fields = ["stage", "customer", "lead", "assigned_to"]
    search_fields = ["title", "notes"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]


class DealDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Deal.objects.filter(is_archived=False).select_related("lead", "customer", "assigned_to")
    serializer_class = DealSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]

    def perform_destroy(self, instance):
        instance.archive()


class QuotationListCreateView(generics.ListCreateAPIView):
    queryset = Quotation.objects.filter(is_archived=False).prefetch_related("items")
    serializer_class = QuotationSerializer
    filterset_fields = ["deal", "customer", "status"]
    search_fields = ["quotation_number", "notes"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        items_input = _resolve_item_refs(data.pop("items_input"))
        deal = data.pop("deal")
        quotation = SalesService.create_quotation(
            deal=deal,
            items_data=items_input,
            actor=request.user,
            request=request,
            **data,
        )
        return Response(QuotationSerializer(quotation).data, status=status.HTTP_201_CREATED)


class QuotationDetailView(generics.RetrieveUpdateAPIView):
    queryset = Quotation.objects.filter(is_archived=False).prefetch_related("items")
    serializer_class = QuotationSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]


class ProposalListCreateView(generics.ListCreateAPIView):
    queryset = Proposal.objects.filter(is_archived=False).prefetch_related("items")
    serializer_class = ProposalSerializer
    filterset_fields = ["deal", "status"]
    search_fields = ["title", "summary"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        items_input = _resolve_item_refs(data.pop("items_input"))
        deal = data.pop("deal")
        proposal = SalesService.create_proposal(
            deal=deal,
            items_data=items_input,
            actor=request.user,
            request=request,
            **data,
        )
        return Response(ProposalSerializer(proposal).data, status=status.HTTP_201_CREATED)


class ProposalDetailView(generics.RetrieveUpdateAPIView):
    queryset = Proposal.objects.filter(is_archived=False).prefetch_related("items")
    serializer_class = ProposalSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]


class ProposalAcceptView(APIView):
    permission_classes = [HasModulePermission("sales.manage")]

    def post(self, request, pk):
        serializer = ProposalAcceptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        proposal = SalesService.accept_proposal(
            pk,
            actor=request.user,
            accepted_by_name=serializer.validated_data["accepted_by_name"],
            create_contract=serializer.validated_data["create_contract"],
            create_services=serializer.validated_data["create_services"],
            request=request,
        )
        return Response(ProposalSerializer(proposal).data, status=status.HTTP_200_OK)


class ProposalRejectView(APIView):
    permission_classes = [HasModulePermission("sales.manage")]

    def post(self, request, pk):
        serializer = ProposalRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        proposal = SalesService.reject_proposal(
            pk,
            actor=request.user,
            reason=serializer.validated_data["reason"],
            request=request,
        )
        return Response(ProposalSerializer(proposal).data, status=status.HTTP_200_OK)


class ContractListCreateView(generics.ListCreateAPIView):
    queryset = Contract.objects.filter(is_archived=False).select_related("deal", "customer", "proposal")
    serializer_class = ContractSerializer
    filterset_fields = ["customer", "status"]
    search_fields = ["contract_number", "title"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]


class ContractDetailView(generics.RetrieveUpdateAPIView):
    queryset = Contract.objects.filter(is_archived=False).select_related("deal", "customer", "proposal")
    serializer_class = ContractSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("sales.view")()]
        return [HasModulePermission("sales.manage")()]

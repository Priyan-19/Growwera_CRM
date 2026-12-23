from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.company.models import TaxRate
from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService
from apps.services.models import Service
from common.permissions import HasModulePermission

from .models import CreditNote, Expense, ExpenseCategory, Invoice, Payment, RecurringInvoice, Refund
from .serializers import (
    CreditNoteSerializer,
    ExpenseCategorySerializer,
    ExpenseSerializer,
    InvoiceSerializer,
    PaymentAllocationInputSerializer,
    PaymentAllocationSerializer,
    PaymentSerializer,
    RecurringInvoiceSerializer,
    RefundSerializer,
)
from .services import FinanceService


class InvoiceListCreateView(generics.ListCreateAPIView):
    queryset = Invoice.objects.filter(is_archived=False).select_related("customer", "deal", "project").prefetch_related("items")
    serializer_class = InvoiceSerializer
    filterset_fields = ["customer", "status", "project", "deal"]
    search_fields = ["invoice_number", "customer__name", "notes"]
    ordering_fields = ["issue_date", "due_date", "total_amount", "balance_due", "created_at"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        raw_items = data.pop("items_input")
        items = []
        for item in raw_items:
            entry = dict(item)
            if entry.get("service"):
                entry["service"] = Service.objects.get(pk=entry["service"])
            if entry.get("tax_rate"):
                entry["tax_rate"] = TaxRate.objects.get(pk=entry["tax_rate"])
            items.append(entry)
        customer = data.pop("customer")
        invoice = FinanceService.create_invoice(
            customer=customer, items_data=items, actor=request.user, request=request, **data
        )
        return Response(InvoiceSerializer(invoice).data, status=status.HTTP_201_CREATED)


class InvoiceDetailView(generics.RetrieveUpdateAPIView):
    queryset = Invoice.objects.filter(is_archived=False).select_related("customer").prefetch_related("items")
    serializer_class = InvoiceSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]


class InvoiceIssueView(APIView):
    permission_classes = [HasModulePermission("finance.manage")]

    def post(self, request, pk):
        invoice = FinanceService.issue_invoice(pk, actor=request.user, request=request)
        NotificationService.notify_roles(
            title=f"Invoice issued: {invoice.invoice_number}",
            message=f"Invoice {invoice.invoice_number} for {invoice.customer.name} ({invoice.total_amount} {invoice.currency}) was issued.",
            notification_type=NotificationTypeChoices.INVOICE_ISSUED,
            related_entity_type="Invoice",
            related_entity_id=str(invoice.id),
            actor=request.user,
        )
        return Response(InvoiceSerializer(invoice).data, status=status.HTTP_200_OK)


class PaymentListCreateView(generics.ListCreateAPIView):
    queryset = Payment.objects.filter(is_archived=False).select_related("customer").prefetch_related("allocations__invoice")
    serializer_class = PaymentSerializer
    filterset_fields = ["customer", "payment_method", "payment_date"]
    search_fields = ["payment_number", "reference_number", "customer__name"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        customer = data.pop("customer")
        amount = data.pop("amount")
        payment = FinanceService.record_payment(
            customer=customer, amount=amount, actor=request.user, request=request, **data
        )
        NotificationService.notify_roles(
            title=f"Payment received: {payment.payment_number}",
            message=f"Recorded payment of {payment.amount} from {payment.customer.name}.",
            notification_type=NotificationTypeChoices.PAYMENT_RECEIVED,
            related_entity_type="Payment",
            related_entity_id=str(payment.id),
            actor=request.user,
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(generics.RetrieveAPIView):
    queryset = Payment.objects.filter(is_archived=False).select_related("customer").prefetch_related("allocations__invoice")
    serializer_class = PaymentSerializer
    permission_classes = [HasModulePermission("finance.view")]


class PaymentAllocateView(APIView):
    permission_classes = [HasModulePermission("finance.manage")]

    def post(self, request, pk):
        serializer = PaymentAllocationInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        allocation = FinanceService.allocate_payment(
            pk,
            invoice_id=serializer.validated_data["invoice"],
            amount=serializer.validated_data["amount"],
            notes=serializer.validated_data["notes"],
            actor=request.user,
            request=request,
        )
        return Response(PaymentAllocationSerializer(allocation).data, status=status.HTTP_201_CREATED)


class ExpenseCategoryListCreateView(generics.ListCreateAPIView):
    queryset = ExpenseCategory.objects.filter(is_archived=False)
    serializer_class = ExpenseCategorySerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]


class ExpenseListCreateView(generics.ListCreateAPIView):
    queryset = Expense.objects.filter(is_archived=False).select_related("category", "project")
    serializer_class = ExpenseSerializer
    filterset_fields = ["category", "project", "status"]
    search_fields = ["vendor_name", "description", "reference_number"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]


class ExpenseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Expense.objects.filter(is_archived=False).select_related("category", "project")
    serializer_class = ExpenseSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]

    def perform_destroy(self, instance):
        instance.archive()


class CreditNoteListCreateView(generics.ListCreateAPIView):
    queryset = CreditNote.objects.filter(is_archived=False).select_related("invoice", "customer")
    serializer_class = CreditNoteSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cn = FinanceService.issue_credit_note(
            invoice_id=serializer.validated_data["invoice"].id,
            amount=serializer.validated_data["amount"],
            reason=serializer.validated_data["reason"],
            actor=request.user,
            request=request,
        )
        return Response(CreditNoteSerializer(cn).data, status=status.HTTP_201_CREATED)


class RefundListCreateView(generics.ListCreateAPIView):
    queryset = Refund.objects.filter(is_archived=False).select_related("payment", "customer")
    serializer_class = RefundSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        refund = FinanceService.create_refund(
            payment_id=serializer.validated_data["payment"].id,
            amount=serializer.validated_data["amount"],
            reason=serializer.validated_data["reason"],
            reference_number=serializer.validated_data.get("reference_number", ""),
            actor=request.user,
            request=request,
        )
        return Response(RefundSerializer(refund).data, status=status.HTTP_201_CREATED)


class RecurringInvoiceListCreateView(generics.ListCreateAPIView):
    queryset = RecurringInvoice.objects.filter(is_archived=False).select_related("customer", "customer_service")
    serializer_class = RecurringInvoiceSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("finance.view")()]
        return [HasModulePermission("finance.manage")()]

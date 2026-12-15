from django.urls import path

from .views import (
    CreditNoteListCreateView,
    ExpenseCategoryListCreateView,
    ExpenseDetailView,
    ExpenseListCreateView,
    InvoiceDetailView,
    InvoiceIssueView,
    InvoiceListCreateView,
    PaymentAllocateView,
    PaymentDetailView,
    PaymentListCreateView,
    RecurringInvoiceListCreateView,
    RefundListCreateView,
)

urlpatterns = [
    path("invoices/", InvoiceListCreateView.as_view(), name="invoice-list-create"),
    path("invoices/<uuid:pk>/", InvoiceDetailView.as_view(), name="invoice-detail"),
    path("invoices/<uuid:pk>/issue/", InvoiceIssueView.as_view(), name="invoice-issue"),
    path("payments/", PaymentListCreateView.as_view(), name="payment-list-create"),
    path("payments/<uuid:pk>/", PaymentDetailView.as_view(), name="payment-detail"),
    path("payments/<uuid:pk>/allocations/", PaymentAllocateView.as_view(), name="payment-allocate"),
    path("expense-categories/", ExpenseCategoryListCreateView.as_view(), name="expense-category-list-create"),
    path("expenses/", ExpenseListCreateView.as_view(), name="expense-list-create"),
    path("expenses/<uuid:pk>/", ExpenseDetailView.as_view(), name="expense-detail"),
    path("credit-notes/", CreditNoteListCreateView.as_view(), name="credit-note-list-create"),
    path("refunds/", RefundListCreateView.as_view(), name="refund-list-create"),
    path("recurring-invoices/", RecurringInvoiceListCreateView.as_view(), name="recurring-invoice-list-create"),
]

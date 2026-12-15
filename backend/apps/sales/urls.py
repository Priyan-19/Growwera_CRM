from django.urls import path

from .views import (
    ContractDetailView,
    ContractListCreateView,
    DealDetailView,
    DealListCreateView,
    ProposalAcceptView,
    ProposalDetailView,
    ProposalListCreateView,
    ProposalRejectView,
    QuotationDetailView,
    QuotationListCreateView,
)

urlpatterns = [
    path("deals/", DealListCreateView.as_view(), name="deal-list-create"),
    path("deals/<uuid:pk>/", DealDetailView.as_view(), name="deal-detail"),
    path("quotations/", QuotationListCreateView.as_view(), name="quotation-list-create"),
    path("quotations/<uuid:pk>/", QuotationDetailView.as_view(), name="quotation-detail"),
    path("proposals/", ProposalListCreateView.as_view(), name="proposal-list-create"),
    path("proposals/<uuid:pk>/", ProposalDetailView.as_view(), name="proposal-detail"),
    path("proposals/<uuid:pk>/accept/", ProposalAcceptView.as_view(), name="proposal-accept"),
    path("proposals/<uuid:pk>/reject/", ProposalRejectView.as_view(), name="proposal-reject"),
    path("contracts/", ContractListCreateView.as_view(), name="contract-list-create"),
    path("contracts/<uuid:pk>/", ContractDetailView.as_view(), name="contract-detail"),
]

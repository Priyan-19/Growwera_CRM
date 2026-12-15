from django.urls import path

from .views import (
    LeadConvertView,
    LeadDetailView,
    LeadDuplicateCheckView,
    LeadListCreateView,
    LeadSourceListCreateView,
)

urlpatterns = [
    path("sources/", LeadSourceListCreateView.as_view(), name="lead-source-list-create"),
    path("duplicates/", LeadDuplicateCheckView.as_view(), name="lead-duplicates"),
    path("", LeadListCreateView.as_view(), name="lead-list-create"),
    path("<uuid:pk>/", LeadDetailView.as_view(), name="lead-detail"),
    path("<uuid:pk>/convert/", LeadConvertView.as_view(), name="lead-convert"),
]

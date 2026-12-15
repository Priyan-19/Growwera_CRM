from django.urls import path

from .views import CompanySettingsView, TaxRateDetailView, TaxRateListCreateView

urlpatterns = [
    path("settings/", CompanySettingsView.as_view(), name="company-settings"),
    path("tax-rates/", TaxRateListCreateView.as_view(), name="tax-rate-list-create"),
    path("tax-rates/<uuid:pk>/", TaxRateDetailView.as_view(), name="tax-rate-detail"),
]

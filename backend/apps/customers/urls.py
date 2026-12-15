from django.urls import path

from .views import CustomerAddressListCreateView, CustomerDetailView, CustomerListCreateView

urlpatterns = [
    path("", CustomerListCreateView.as_view(), name="customer-list-create"),
    path("<uuid:pk>/", CustomerDetailView.as_view(), name="customer-detail"),
    path(
        "<uuid:customer_id>/addresses/",
        CustomerAddressListCreateView.as_view(),
        name="customer-address-list-create",
    ),
]

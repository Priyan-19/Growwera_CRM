from django.urls import path

from .views import (
    CustomerServiceActivateView,
    CustomerServiceCancelView,
    CustomerServiceDetailView,
    CustomerServiceListCreateView,
    ServiceCategoryListCreateView,
    ServiceDetailView,
    ServiceListCreateView,
)

urlpatterns = [
    path("categories/", ServiceCategoryListCreateView.as_view(), name="service-category-list-create"),
    path("", ServiceListCreateView.as_view(), name="service-list-create"),
    path("<uuid:pk>/", ServiceDetailView.as_view(), name="service-detail"),
    path("customer-services/", CustomerServiceListCreateView.as_view(), name="customer-service-list-create"),
    path("customer-services/<uuid:pk>/", CustomerServiceDetailView.as_view(), name="customer-service-detail"),
    path("customer-services/<uuid:pk>/activate/", CustomerServiceActivateView.as_view(), name="customer-service-activate"),
    path("customer-services/<uuid:pk>/cancel/", CustomerServiceCancelView.as_view(), name="customer-service-cancel"),
]

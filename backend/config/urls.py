from django.contrib import admin
from django.db import connections
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.company.views import AppVersionView
from graphql_api.schema import schema
from graphql_api.views import JWTGraphQLView


def health_check(_request):
    return JsonResponse({"status": "ok"})


def readiness_check(_request):
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"status": "unavailable", "database": "error"}, status=503)
    return JsonResponse({"status": "ready", "database": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health-check"),
    path("health/ready/", readiness_check, name="readiness-check"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("graphql/", JWTGraphQLView.as_view(schema=schema), name="graphql"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/users/", include("apps.users.urls")),
    path("api/v1/company/", include("apps.company.urls")),
    path("api/v1/app-version/", AppVersionView.as_view(), name="app-version"),
    path("api/v1/audit-logs/", include("apps.audit.urls")),
    path("api/v1/leads/", include("apps.leads.urls")),
    path("api/v1/customers/", include("apps.customers.urls")),
    path("api/v1/contacts/", include("apps.contacts.urls")),
    path("api/v1/services/", include("apps.services.urls")),
    path("api/v1/sales/", include("apps.sales.urls")),
    path("api/v1/projects/", include("apps.projects.urls")),
    path("api/v1/tasks/", include("apps.tasks.urls")),
    path("api/v1/finance/", include("apps.finance.urls")),
    path("api/v1/employees/", include("apps.employees.urls")),
    path("api/v1/communication/", include("apps.communication.urls")),
    path("api/v1/documents/", include("apps.documents.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/dashboard/", include("apps.dashboard.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
]

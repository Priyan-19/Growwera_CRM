from django.urls import path

from .views import ReportDetailView

urlpatterns = [
    path("<str:report_name>/", ReportDetailView.as_view(), name="report-detail"),
]

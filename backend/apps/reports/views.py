import csv
from django.http import HttpResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasModulePermission

from .services import ReportService


class ReportDetailView(APIView):
    permission_classes = [HasModulePermission("reports.view")]

    def get(self, request, report_name: str):
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        try:
            rows = ReportService.generate(report_name, date_from=date_from, date_to=date_to)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)

        if request.query_params.get("export") == "csv":
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = f'attachment; filename="{report_name}.csv"'
            if rows:
                writer = csv.DictWriter(response, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)
            return response

        return Response({"report": report_name, "rows": rows}, status=status.HTTP_200_OK)

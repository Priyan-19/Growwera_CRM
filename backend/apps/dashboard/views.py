from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasModulePermission

from .services import DashboardService


class DashboardOverviewView(APIView):
    permission_classes = [HasModulePermission("dashboard.view")]

    def get(self, request):
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        data = DashboardService.get_overview(date_from=date_from, date_to=date_to)
        return Response(data, status=status.HTTP_200_OK)

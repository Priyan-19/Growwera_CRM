from rest_framework import generics

from common.permissions import HasModulePermission

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogListView(generics.ListAPIView):
    queryset = AuditLog.objects.select_related("actor").all()
    serializer_class = AuditLogSerializer
    permission_classes = [HasModulePermission("audit.view")]
    filterset_fields = ["action", "entity_type", "entity_id"]
    search_fields = ["action", "entity_type", "entity_id", "actor_email"]
    ordering_fields = ["created_at", "action"]

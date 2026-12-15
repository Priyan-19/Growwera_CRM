from django.http import HttpResponse
from rest_framework import generics, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import AuditService
from common.permissions import HasModulePermission

from .models import Document
from .serializers import DocumentSerializer
from .storage import StorageBackend


class DocumentListCreateView(generics.ListCreateAPIView):
    queryset = Document.objects.filter(is_archived=False).select_related("uploaded_by")
    serializer_class = DocumentSerializer
    parser_classes = [MultiPartParser, FormParser]
    filterset_fields = ["lead", "customer", "project", "task", "invoice", "employee"]
    search_fields = ["file_name", "mime_type"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("documents.view")()]
        return [HasModulePermission("documents.manage")()]

    def create(self, request, *args, **kwargs):
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"detail": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)

        storage_key = StorageBackend.save_file(uploaded)
        doc = Document.objects.create(
            file_name=uploaded.name[:255],
            mime_type=uploaded.content_type or "application/octet-stream",
            file_size=uploaded.size,
            storage_key=storage_key,
            uploaded_by=request.user,
            lead_id=request.data.get("lead") or None,
            customer_id=request.data.get("customer") or None,
            project_id=request.data.get("project") or None,
            task_id=request.data.get("task") or None,
            invoice_id=request.data.get("invoice") or None,
            employee_id=request.data.get("employee") or None,
        )
        AuditService.record(
            action="DOCUMENT_UPLOADED",
            entity_type="Document",
            entity_id=str(doc.id),
            actor=request.user,
            changes={"file_name": doc.file_name, "size": doc.file_size},
            request=request,
        )
        return Response(DocumentSerializer(doc).data, status=status.HTTP_201_CREATED)


class DocumentDetailView(generics.RetrieveDestroyAPIView):
    queryset = Document.objects.filter(is_archived=False)
    serializer_class = DocumentSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("documents.view")()]
        return [HasModulePermission("documents.manage")()]

    def perform_destroy(self, instance):
        instance.archive()
        AuditService.record(
            action="DOCUMENT_ARCHIVED",
            entity_type="Document",
            entity_id=str(instance.id),
            actor=self.request.user,
            changes={"file_name": instance.file_name},
            request=self.request,
        )


class DocumentDownloadView(APIView):
    permission_classes = [HasModulePermission("documents.view")]

    def get(self, request, pk):
        doc = generics.get_object_or_404(Document, pk=pk, is_archived=False)
        content = StorageBackend.read_file(doc.storage_key)
        response = HttpResponse(content, content_type=doc.mime_type)
        response["Content-Disposition"] = f'attachment; filename="{doc.file_name}"'
        return response

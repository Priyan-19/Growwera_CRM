from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService
from common.permissions import HasModulePermission

from .models import Project, ProjectDeliverable, ProjectMember, ProjectMilestone, ProjectTemplate
from .serializers import (
    ApplyTemplateSerializer,
    DeliverableReviewSerializer,
    ProjectDeliverableSerializer,
    ProjectMemberSerializer,
    ProjectMilestoneSerializer,
    ProjectSerializer,
    ProjectTemplateSerializer,
)
from .services import ProjectManagementService


class ProjectTemplateListCreateView(generics.ListCreateAPIView):
    queryset = ProjectTemplate.objects.filter(is_archived=False).prefetch_related("template_tasks")
    serializer_class = ProjectTemplateSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("projects.view")()]
        return [HasModulePermission("projects.manage")()]


class ProjectTemplatePreviewView(APIView):
    permission_classes = [HasModulePermission("projects.view")]

    def get(self, request, pk):
        template = generics.get_object_or_404(ProjectTemplate, pk=pk, is_archived=False)
        return Response(ProjectManagementService.preview_template(template), status=status.HTTP_200_OK)


class ProjectListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectSerializer
    filterset_fields = ["customer", "status", "priority", "manager"]
    search_fields = ["name", "description", "customer__name"]
    ordering_fields = ["created_at", "due_date", "priority"]

    def get_queryset(self):
        qs = Project.objects.filter(is_archived=False).select_related("customer", "manager").prefetch_related("milestones", "members")
        user = self.request.user
        if user.role == "EMPLOYEE":
            qs = qs.filter(members__user=user).distinct()
        return qs

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("projects.view")()]
        return [HasModulePermission("projects.manage")()]

    def perform_create(self, serializer):
        project = serializer.save()
        if project.manager:
            NotificationService.notify(
                project.manager,
                title=f"New project assigned: {project.name}",
                message=f"You are assigned as manager for project '{project.name}'.",
                notification_type=NotificationTypeChoices.PROJECT_ASSIGNED,
                related_entity_type="Project",
                related_entity_id=str(project.id),
                actor=self.request.user,
            )


class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        qs = Project.objects.filter(is_archived=False).select_related("customer", "manager").prefetch_related("milestones", "members")
        user = self.request.user
        if user.role == "EMPLOYEE":
            qs = qs.filter(members__user=user).distinct()
        return qs

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("projects.view")()]
        return [HasModulePermission("projects.manage")()]

    def perform_destroy(self, instance):
        instance.archive()


class ProjectApplyTemplateView(APIView):
    permission_classes = [HasModulePermission("projects.manage")]

    def post(self, request, pk):
        serializer = ApplyTemplateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = ProjectManagementService.apply_template(
            pk,
            serializer.validated_data["template_id"],
            actor=request.user,
            confirm=serializer.validated_data["confirm"],
            request=request,
        )
        return Response(ProjectSerializer(project).data, status=status.HTTP_200_OK)


class ProjectMilestoneListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectMilestoneSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("projects.view")()]
        return [HasModulePermission("projects.manage")()]

    def get_queryset(self):
        return ProjectMilestone.objects.filter(
            project_id=self.kwargs["project_id"], is_archived=False
        )

    def perform_create(self, serializer):
        project = generics.get_object_or_404(Project, pk=self.kwargs["project_id"], is_archived=False)
        serializer.save(project=project)


class ProjectMemberListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectMemberSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("projects.view")()]
        return [HasModulePermission("projects.manage")()]

    def get_queryset(self):
        return ProjectMember.objects.filter(project_id=self.kwargs["project_id"]).select_related("user")

    def create(self, request, *args, **kwargs):
        project = generics.get_object_or_404(Project, pk=self.kwargs["project_id"], is_archived=False)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member = ProjectManagementService.add_member(
            project,
            user=serializer.validated_data["user"],
            role_in_project=serializer.validated_data.get("role_in_project", "Member"),
        )
        NotificationService.notify(
            member.user,
            title=f"Added to project: {project.name}",
            message=f"You were added to project '{project.name}' as {member.role_in_project}.",
            notification_type=NotificationTypeChoices.PROJECT_ASSIGNED,
            related_entity_type="Project",
            related_entity_id=str(project.id),
            actor=request.user,
        )
        return Response(ProjectMemberSerializer(member).data, status=status.HTTP_201_CREATED)


class ProjectDeliverableListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectDeliverableSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("projects.view")()]
        return [HasModulePermission("projects.manage")()]

    def get_queryset(self):
        return ProjectDeliverable.objects.filter(project_id=self.kwargs["project_id"])

    def perform_create(self, serializer):
        project = generics.get_object_or_404(Project, pk=self.kwargs["project_id"], is_archived=False)
        serializer.save(project=project)


class DeliverableReviewView(APIView):
    permission_classes = [HasModulePermission("projects.manage")]

    def post(self, request, pk):
        serializer = DeliverableReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        deliverable = ProjectManagementService.review_deliverable(
            pk,
            status_choice=serializer.validated_data["status"],
            review_notes=serializer.validated_data["review_notes"],
            actor=request.user,
            request=request,
        )
        return Response(ProjectDeliverableSerializer(deliverable).data, status=status.HTTP_200_OK)

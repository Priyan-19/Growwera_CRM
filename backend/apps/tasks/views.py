from django.db.models import Q
from rest_framework import generics, status
from rest_framework.response import Response

from common.permissions import HasModulePermission
from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService

from .models import Task, TaskComment, TimeEntry
from .serializers import TaskCommentSerializer, TaskSerializer, TimeEntrySerializer
from .services import TaskService


class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    filterset_fields = ["status", "priority", "project", "milestone", "lead", "customer", "invoice"]
    search_fields = ["title", "description"]
    ordering_fields = ["due_date", "priority", "created_at"]

    def get_queryset(self):
        qs = Task.objects.filter(is_archived=False).select_related(
            "project", "milestone", "lead", "customer", "invoice", "creator"
        ).prefetch_related("assignments__user")
        user = self.request.user
        if user.role == "EMPLOYEE":
            qs = qs.filter(Q(assignments__user=user) | Q(creator=user)).distinct()
        return qs

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("tasks.view")()]
        return [HasModulePermission("tasks.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        assignee_ids = data.pop("assignee_ids", None)
        task = TaskService.create_task(
            creator=request.user, assignee_ids=assignee_ids, **data
        )
        return Response(TaskSerializer(task).data, status=status.HTTP_201_CREATED)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        qs = Task.objects.filter(is_archived=False).prefetch_related("assignments__user")
        user = self.request.user
        if user.role == "EMPLOYEE":
            qs = qs.filter(Q(assignments__user=user) | Q(creator=user)).distinct()
        return qs

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("tasks.view")()]
        return [HasModulePermission("tasks.manage")()]

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        assignee_ids = data.pop("assignee_ids", None)
        task = TaskService.update_task(instance, assignee_ids=assignee_ids, actor=request.user, **data)
        return Response(TaskSerializer(task).data, status=status.HTTP_200_OK)

    def perform_destroy(self, instance):
        instance.archive()


class TaskCommentListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskCommentSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("tasks.view")()]
        return [HasModulePermission("tasks.manage")()]

    def get_queryset(self):
        return TaskComment.objects.filter(task_id=self.kwargs["task_id"]).select_related("author")

    def perform_create(self, serializer):
        task = generics.get_object_or_404(Task, pk=self.kwargs["task_id"], is_archived=False)
        comment = serializer.save(task=task, author=self.request.user)
        assignees = [a.user for a in task.assignments.select_related("user").all()]
        NotificationService.notify_many(
            [*assignees, task.creator],
            title=f"New comment on task: {task.title}",
            message=comment.body[:180],
            notification_type=NotificationTypeChoices.TASK_COMMENT,
            related_entity_type="Task",
            related_entity_id=str(task.id),
            actor=self.request.user,
        )


class TimeEntryListCreateView(generics.ListCreateAPIView):
    serializer_class = TimeEntrySerializer
    filterset_fields = ["project", "task", "billable", "date"]

    def get_queryset(self):
        qs = TimeEntry.objects.select_related("user", "project", "task")
        if self.request.user.role == "EMPLOYEE":
            qs = qs.filter(user=self.request.user)
        return qs

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("tasks.view")()]
        return [HasModulePermission("tasks.manage")()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

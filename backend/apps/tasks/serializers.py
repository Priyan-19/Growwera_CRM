from rest_framework import serializers

from .models import Task, TaskAssignment, TaskComment, TimeEntry


class TaskAssignmentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = TaskAssignment
        fields = ("id", "user", "user_name", "user_email", "created_at")


class TaskCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.full_name", read_only=True)

    class Meta:
        model = TaskComment
        fields = ("id", "task", "author", "author_name", "body", "created_at")
        read_only_fields = ("id", "task", "author", "created_at")


class TaskSerializer(serializers.ModelSerializer):
    assignments = TaskAssignmentSerializer(many=True, read_only=True)
    assignee_ids = serializers.ListField(
        child=serializers.UUIDField(), write_only=True, required=False
    )

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "parent_task",
            "project",
            "milestone",
            "lead",
            "customer",
            "invoice",
            "creator",
            "priority",
            "status",
            "start_date",
            "due_date",
            "reminder_at",
            "is_recurring",
            "recurrence_rule",
            "assignments",
            "assignee_ids",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "creator", "assignments", "created_at", "updated_at")


class TimeEntrySerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = TimeEntry
        fields = (
            "id",
            "task",
            "project",
            "user",
            "user_name",
            "date",
            "hours",
            "billable",
            "notes",
            "created_at",
        )
        read_only_fields = ("id", "user", "created_at")

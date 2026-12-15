from rest_framework import serializers

from .models import (
    Project,
    ProjectDeliverable,
    ProjectMember,
    ProjectMilestone,
    ProjectTemplate,
    ProjectTemplateTask,
)


class ProjectTemplateTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectTemplateTask
        fields = ("id", "milestone_title", "title", "description", "estimated_hours", "order")


class ProjectTemplateSerializer(serializers.ModelSerializer):
    template_tasks = ProjectTemplateTaskSerializer(many=True, read_only=True)
    tasks_input = ProjectTemplateTaskSerializer(many=True, write_only=True, required=False)

    class Meta:
        model = ProjectTemplate
        fields = (
            "id",
            "name",
            "project_type",
            "description",
            "default_budget",
            "template_tasks",
            "tasks_input",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def create(self, validated_data):
        tasks_data = validated_data.pop("tasks_input", [])
        template = ProjectTemplate.objects.create(**validated_data)
        for idx, t in enumerate(tasks_data, start=1):
            t.setdefault("order", idx)
            ProjectTemplateTask.objects.create(template=template, **t)
        return template


class ProjectMemberSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = ProjectMember
        fields = ("id", "project", "user", "user_email", "user_name", "role_in_project", "created_at")
        read_only_fields = ("id", "project", "created_at")


class ProjectMilestoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectMilestone
        fields = (
            "id",
            "project",
            "title",
            "description",
            "due_date",
            "amount",
            "status",
            "order",
            "approved_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "project", "approved_at", "created_at", "updated_at")


class ProjectDeliverableSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectDeliverable
        fields = (
            "id",
            "project",
            "milestone",
            "title",
            "description",
            "status",
            "submitted_at",
            "reviewed_at",
            "review_notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "project", "submitted_at", "reviewed_at", "created_at", "updated_at")


class ProjectSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    milestones = ProjectMilestoneSerializer(many=True, read_only=True)
    members = ProjectMemberSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = (
            "id",
            "name",
            "description",
            "customer",
            "customer_name",
            "deal",
            "customer_service",
            "project_type",
            "start_date",
            "due_date",
            "budget",
            "currency",
            "manager",
            "priority",
            "status",
            "applied_template",
            "client_approval_status",
            "client_approval_notes",
            "milestones",
            "members",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "applied_template", "created_at", "updated_at")


class ApplyTemplateSerializer(serializers.Serializer):
    template_id = serializers.UUIDField()
    confirm = serializers.BooleanField()


class DeliverableReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["APPROVED", "CHANGES_REQUESTED"])
    review_notes = serializers.CharField(required=False, allow_blank=True, default="")

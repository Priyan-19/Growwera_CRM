from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.customers.models import Customer
from apps.sales.models import Deal
from apps.services.models import CustomerService
from common.models import ArchivableModel, TimeStampedUUIDModel


class ProjectStatusChoices(models.TextChoices):
    PLANNING = "PLANNING", "Planning"
    NOT_STARTED = "NOT_STARTED", "Not Started"
    IN_PROGRESS = "IN_PROGRESS", "In Progress"
    ON_HOLD = "ON_HOLD", "On Hold"
    REVIEW = "REVIEW", "Review"
    COMPLETED = "COMPLETED", "Completed"
    CANCELLED = "CANCELLED", "Cancelled"


class ProjectPriorityChoices(models.TextChoices):
    LOW = "LOW", "Low"
    MEDIUM = "MEDIUM", "Medium"
    HIGH = "HIGH", "High"
    URGENT = "URGENT", "Urgent"


class ApprovalStatusChoices(models.TextChoices):
    PENDING = "PENDING", "Pending"
    SUBMITTED = "SUBMITTED", "Submitted"
    APPROVED = "APPROVED", "Approved"
    CHANGES_REQUESTED = "CHANGES_REQUESTED", "Changes Requested"


class ProjectTemplate(ArchivableModel):
    name = models.CharField(max_length=200, unique=True)
    project_type = models.CharField(max_length=100, blank=True, default="")
    description = models.TextField(blank=True, default="")
    default_budget = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )

    class Meta:
        db_table = "projecttemplates"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class ProjectTemplateTask(TimeStampedUUIDModel):
    template = models.ForeignKey(
        ProjectTemplate, on_delete=models.CASCADE, related_name="template_tasks"
    )
    milestone_title = models.CharField(max_length=200, blank=True, default="")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    estimated_hours = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "projecttemplatetasks"
        ordering = ["order", "created_at"]


class Project(ArchivableModel):
    name = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True, default="")
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="projects"
    )
    deal = models.ForeignKey(
        Deal, null=True, blank=True, on_delete=models.SET_NULL, related_name="projects"
    )
    customer_service = models.ForeignKey(
        CustomerService, null=True, blank=True, on_delete=models.SET_NULL, related_name="projects"
    )
    project_type = models.CharField(max_length=100, blank=True, default="")
    start_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True, db_index=True)
    budget = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=10, default="INR")
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="managed_projects",
    )
    priority = models.CharField(
        max_length=20,
        choices=ProjectPriorityChoices.choices,
        default=ProjectPriorityChoices.MEDIUM,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=ProjectStatusChoices.choices,
        default=ProjectStatusChoices.PLANNING,
        db_index=True,
    )
    applied_template = models.ForeignKey(
        ProjectTemplate, null=True, blank=True, on_delete=models.SET_NULL, related_name="projects"
    )
    client_approval_status = models.CharField(
        max_length=25,
        choices=ApprovalStatusChoices.choices,
        default=ApprovalStatusChoices.PENDING,
    )
    client_approval_notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "projects"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name


class ProjectMember(TimeStampedUUIDModel):
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="members"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="project_memberships"
    )
    role_in_project = models.CharField(max_length=100, blank=True, default="Member")

    class Meta:
        db_table = "projectmembers"
        unique_together = ("project", "user")


class ProjectMilestone(ArchivableModel):
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="milestones"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    due_date = models.DateField(null=True, blank=True)
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )
    status = models.CharField(
        max_length=25,
        choices=ApprovalStatusChoices.choices,
        default=ApprovalStatusChoices.PENDING,
        db_index=True,
    )
    order = models.PositiveIntegerField(default=0)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "projectmilestones"
        ordering = ["order", "created_at"]


class ProjectDeliverable(TimeStampedUUIDModel):
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="deliverables"
    )
    milestone = models.ForeignKey(
        ProjectMilestone, null=True, blank=True, on_delete=models.SET_NULL, related_name="deliverables"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=25,
        choices=ApprovalStatusChoices.choices,
        default=ApprovalStatusChoices.PENDING,
    )
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "projectdeliverables"
        ordering = ["-created_at"]

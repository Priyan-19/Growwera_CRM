from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.services import AuditService
from apps.tasks.models import Task

from .models import (
    ApprovalStatusChoices,
    Project,
    ProjectDeliverable,
    ProjectMember,
    ProjectMilestone,
    ProjectTemplate,
)


class ProjectManagementService:
    @staticmethod
    def preview_template(template: ProjectTemplate) -> dict:
        tasks = list(template.template_tasks.all())
        milestones: dict[str, list[dict]] = {}
        for t in tasks:
            key = t.milestone_title or "General"
            milestones.setdefault(key, []).append(
                {
                    "title": t.title,
                    "description": t.description,
                    "estimated_hours": str(t.estimated_hours) if t.estimated_hours is not None else None,
                    "order": t.order,
                }
            )
        return {
            "template_id": str(template.id),
            "name": template.name,
            "project_type": template.project_type,
            "milestones": [
                {"title": m_title, "tasks": m_tasks} for m_title, m_tasks in milestones.items()
            ],
        }

    @staticmethod
    @transaction.atomic
    def apply_template(
        project_id,
        template_id,
        *,
        actor,
        confirm: bool = False,
        request=None,
    ) -> Project:
        if not confirm:
            raise ValidationError("Explicit confirmation is required to apply a project template.")

        project = Project.objects.select_for_update().get(pk=project_id, is_archived=False)
        template = ProjectTemplate.objects.prefetch_related("template_tasks").get(
            pk=template_id, is_archived=False
        )
        if project.applied_template_id == template.id:
            raise ValidationError("This template has already been applied to this project.")
        if project.applied_template_id is not None:
            raise ValidationError("A template has already been applied to this project.")

        milestone_cache: dict[str, ProjectMilestone] = {}
        order_counter = 1
        for tmpl_task in template.template_tasks.all():
            m_title = tmpl_task.milestone_title or "Project Kickoff"
            if m_title not in milestone_cache:
                milestone_cache[m_title] = ProjectMilestone.objects.create(
                    project=project,
                    title=m_title,
                    order=order_counter,
                )
                order_counter += 1
            Task.objects.create(
                title=tmpl_task.title,
                description=tmpl_task.description,
                project=project,
                milestone=milestone_cache[m_title],
                customer=project.customer,
                creator=actor,
            )

        project.applied_template = template
        if project.budget is None and template.default_budget is not None:
            project.budget = template.default_budget
        project.save(update_fields=["applied_template", "budget", "updated_at"])

        AuditService.record(
            action="PROJECT_TEMPLATE_APPLIED",
            entity_type="Project",
            entity_id=str(project.id),
            actor=actor,
            changes={"template_id": str(template.id), "template_name": template.name},
            request=request,
        )
        return project

    @staticmethod
    @transaction.atomic
    def review_deliverable(
        deliverable_id, *, status_choice: str, review_notes: str = "", actor=None, request=None
    ) -> ProjectDeliverable:
        if status_choice not in (ApprovalStatusChoices.APPROVED, ApprovalStatusChoices.CHANGES_REQUESTED):
            raise ValidationError("Review status must be APPROVED or CHANGES_REQUESTED.")
        deliverable = ProjectDeliverable.objects.select_for_update().get(pk=deliverable_id)
        deliverable.status = status_choice
        deliverable.review_notes = review_notes
        deliverable.reviewed_at = timezone.now()
        deliverable.save(update_fields=["status", "review_notes", "reviewed_at", "updated_at"])
        AuditService.record(
            action="DELIVERABLE_REVIEWED",
            entity_type="ProjectDeliverable",
            entity_id=str(deliverable.id),
            actor=actor,
            changes={"status": status_choice},
            request=request,
        )
        return deliverable

    @staticmethod
    @transaction.atomic
    def add_member(project: Project, *, user, role_in_project: str = "Member") -> ProjectMember:
        member, _ = ProjectMember.objects.update_or_create(
            project=project, user=user, defaults={"role_in_project": role_in_project}
        )
        return member

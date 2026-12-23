from django.db import transaction

from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService
from apps.users.models import User

from .models import Task, TaskAssignment


class TaskService:
    @staticmethod
    @transaction.atomic
    def create_task(*, creator, assignee_ids=None, **data) -> Task:
        task = Task.objects.create(creator=creator, **data)
        if assignee_ids:
            TaskAssignment.objects.bulk_create(
                [TaskAssignment(task=task, user_id=uid) for uid in assignee_ids]
            )
            users = User.objects.filter(id__in=assignee_ids, is_active=True)
            NotificationService.notify_many(
                users,
                title=f"New task assigned: {task.title}",
                message=f"You were assigned to task '{task.title}'" + (f" (due {task.due_date})" if task.due_date else "."),
                notification_type=NotificationTypeChoices.TASK_ASSIGNED,
                related_entity_type="Task",
                related_entity_id=str(task.id),
                actor=creator,
            )
        return task

    @staticmethod
    @transaction.atomic
    def update_task(task: Task, *, assignee_ids=None, actor=None, **data) -> Task:
        prev_status = task.status
        prev_assignee_ids = set(task.assignments.values_list("user_id", flat=True))
        for k, v in data.items():
            setattr(task, k, v)
        task.save()
        if assignee_ids is not None:
            TaskAssignment.objects.filter(task=task).delete()
            TaskAssignment.objects.bulk_create(
                [TaskAssignment(task=task, user_id=uid) for uid in assignee_ids]
            )
            new_ids = [uid for uid in assignee_ids if uid not in prev_assignee_ids]
            if new_ids:
                users = User.objects.filter(id__in=new_ids, is_active=True)
                NotificationService.notify_many(
                    users,
                    title=f"Task assigned: {task.title}",
                    message=f"You were assigned to task '{task.title}'.",
                    notification_type=NotificationTypeChoices.TASK_ASSIGNED,
                    related_entity_type="Task",
                    related_entity_id=str(task.id),
                    actor=actor,
                )
        if task.status != prev_status:
            assignees = [a.user for a in task.assignments.select_related("user").all()]
            recipients = [*assignees, task.creator]
            NotificationService.notify_many(
                recipients,
                title=f"Task status updated: {task.title}",
                message=f"Task '{task.title}' moved from {prev_status} to {task.status}.",
                notification_type=NotificationTypeChoices.TASK_STATUS,
                related_entity_type="Task",
                related_entity_id=str(task.id),
                actor=actor,
            )
        return task

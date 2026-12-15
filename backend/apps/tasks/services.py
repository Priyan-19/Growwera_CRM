from django.db import transaction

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
        return task

    @staticmethod
    @transaction.atomic
    def update_task(task: Task, *, assignee_ids=None, **data) -> Task:
        for k, v in data.items():
            setattr(task, k, v)
        task.save()
        if assignee_ids is not None:
            TaskAssignment.objects.filter(task=task).delete()
            TaskAssignment.objects.bulk_create(
                [TaskAssignment(task=task, user_id=uid) for uid in assignee_ids]
            )
        return task

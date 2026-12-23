import logging
from celery import shared_task
from django.utils import timezone

from apps.finance.models import Invoice, InvoiceStatusChoices
from apps.leads.models import Lead
from apps.services.models import CustomerService, CustomerServiceStatusChoices
from apps.tasks.models import Task, TaskStatusChoices
from apps.users.models import User, UserRoleChoices

from .models import Notification, NotificationTypeChoices

logger = logging.getLogger("apps.notifications")


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def generate_due_reminders(self):
    """Idempotent daily reminder generator for lead follow-ups, due invoices, and renewals."""
    try:
        today = timezone.localdate()
        owners = list(User.objects.filter(role=UserRoleChoices.OWNER, is_active=True))
        if not owners:
            return {"created": 0}

        created = 0
        # 1. Lead follow-ups due today
        for lead in Lead.objects.filter(is_archived=False, follow_up_date=today):
            recipient = lead.assigned_to or owners[0]
            _, is_new = Notification.objects.get_or_create(
                recipient=recipient,
                notification_type=NotificationTypeChoices.FOLLOW_UP,
                related_entity_type="Lead",
                related_entity_id=str(lead.id),
                defaults={
                    "title": f"Follow-up due: {lead.name}",
                    "message": f"Scheduled follow-up for lead {lead.name} is due today.",
                },
            )
            if is_new:
                created += 1

        # 2. Overdue / due invoices
        for inv in Invoice.objects.filter(
            is_archived=False,
            status__in=[InvoiceStatusChoices.ISSUED, InvoiceStatusChoices.PARTIALLY_PAID],
            due_date__lte=today,
        ):
            if inv.due_date and inv.due_date < today and inv.status != InvoiceStatusChoices.OVERDUE:
                inv.status = InvoiceStatusChoices.OVERDUE
                inv.save(update_fields=["status", "updated_at"])
            _, is_new = Notification.objects.get_or_create(
                recipient=owners[0],
                notification_type=NotificationTypeChoices.INVOICE_DUE,
                related_entity_type="Invoice",
                related_entity_id=str(inv.id),
                defaults={
                    "title": f"Invoice due: {inv.invoice_number}",
                    "message": f"Invoice {inv.invoice_number} has balance due {inv.balance_due} {inv.currency}.",
                },
            )
            if is_new:
                created += 1

        # 3. Upcoming renewals (within 7 days)
        soon = today + timezone.timedelta(days=7)
        for cs in CustomerService.objects.filter(
            is_archived=False,
            status=CustomerServiceStatusChoices.ACTIVE,
            renewal_date__range=(today, soon),
        ):
            _, is_new = Notification.objects.get_or_create(
                recipient=owners[0],
                notification_type=NotificationTypeChoices.RENEWAL,
                related_entity_type="CustomerService",
                related_entity_id=str(cs.id),
                defaults={
                    "title": f"Service renewal approaching: {cs.service_name_snapshot}",
                    "message": f"Renewal date for {cs.service_name_snapshot} is {cs.renewal_date}.",
                },
            )
            if is_new:
                created += 1

        # 4. Tasks due today or overdue (with active assignees)
        due_tasks = (
            Task.objects.filter(
                is_archived=False,
                due_date__lte=today,
            )
            .exclude(status=TaskStatusChoices.DONE)
            .prefetch_related("assignments__user")
        )
        for task in due_tasks:
            assignees = [a.user for a in task.assignments.all() if a.user.is_active]
            if not assignees and task.creator and task.creator.is_active:
                assignees = [task.creator]
            for user in assignees:
                _, is_new = Notification.objects.get_or_create(
                    recipient=user,
                    notification_type=NotificationTypeChoices.TASK_ASSIGNED,
                    related_entity_type="Task",
                    related_entity_id=str(task.id),
                    defaults={
                        "title": f"Task due: {task.title}",
                        "message": f"Task '{task.title}' is due on {task.due_date}.",
                    },
                )
                if is_new:
                    created += 1

        return {"created": created}
    except Exception as exc:
        logger.exception("Failed generating due reminders")
        raise self.retry(exc=exc)

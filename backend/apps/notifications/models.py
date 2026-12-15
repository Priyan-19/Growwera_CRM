from django.conf import settings
from django.db import models

from common.models import TimeStampedUUIDModel


class NotificationTypeChoices(models.TextChoices):
    FOLLOW_UP = "FOLLOW_UP", "Follow-up"
    INVOICE_DUE = "INVOICE_DUE", "Invoice Due"
    RENEWAL = "RENEWAL", "Renewal"
    TASK_ASSIGNED = "TASK_ASSIGNED", "Task Assigned"
    SYSTEM = "SYSTEM", "System"


class Notification(TimeStampedUUIDModel):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationTypeChoices.choices,
        default=NotificationTypeChoices.SYSTEM,
    )
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    related_entity_type = models.CharField(max_length=64, blank=True, default="")
    related_entity_id = models.CharField(max_length=64, blank=True, default="")

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]

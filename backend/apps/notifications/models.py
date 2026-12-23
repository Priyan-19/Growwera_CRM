from django.conf import settings
from django.db import models

from common.models import TimeStampedUUIDModel


class NotificationTypeChoices(models.TextChoices):
    FOLLOW_UP = "FOLLOW_UP", "Follow-up"
    LEAD_ASSIGNED = "LEAD_ASSIGNED", "Lead Assigned"
    LEAD_CONVERTED = "LEAD_CONVERTED", "Lead Converted"
    DEAL_STAGE = "DEAL_STAGE", "Deal Stage Changed"
    PROPOSAL_STATUS = "PROPOSAL_STATUS", "Proposal Status"
    PROJECT_ASSIGNED = "PROJECT_ASSIGNED", "Project Assigned"
    PROJECT_MILESTONE = "PROJECT_MILESTONE", "Project Milestone"
    TASK_ASSIGNED = "TASK_ASSIGNED", "Task Assigned"
    TASK_STATUS = "TASK_STATUS", "Task Status"
    TASK_COMMENT = "TASK_COMMENT", "Task Comment"
    INVOICE_DUE = "INVOICE_DUE", "Invoice Due"
    INVOICE_ISSUED = "INVOICE_ISSUED", "Invoice Issued"
    PAYMENT_RECEIVED = "PAYMENT_RECEIVED", "Payment Received"
    RENEWAL = "RENEWAL", "Renewal"
    TICKET_CREATED = "TICKET_CREATED", "Ticket Created"
    TICKET_REPLY = "TICKET_REPLY", "Ticket Reply"
    LEAVE_REQUEST = "LEAVE_REQUEST", "Leave Request"
    LEAVE_STATUS = "LEAVE_STATUS", "Leave Status"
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

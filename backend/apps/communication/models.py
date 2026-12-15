from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.customers.models import Customer
from apps.finance.models import Invoice
from apps.leads.models import Lead
from apps.projects.models import Project
from apps.sales.models import Deal
from common.models import ArchivableModel, TimeStampedUUIDModel


class ActivityTypeChoices(models.TextChoices):
    CALL = "CALL", "Call"
    EMAIL = "EMAIL", "Email"
    MEETING = "MEETING", "Meeting"
    NOTE = "NOTE", "Note"
    FOLLOW_UP = "FOLLOW_UP", "Follow-up"
    STATUS_CHANGE = "STATUS_CHANGE", "Status Change"
    APPROVAL = "APPROVAL", "Approval"


class Activity(TimeStampedUUIDModel):
    activity_type = models.CharField(
        max_length=20, choices=ActivityTypeChoices.choices, db_index=True
    )
    subject = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    activity_at = models.DateTimeField(default=timezone.now, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="activities",
    )
    lead = models.ForeignKey(
        Lead, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )
    customer = models.ForeignKey(
        Customer, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )
    deal = models.ForeignKey(
        Deal, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )
    project = models.ForeignKey(
        Project, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )
    invoice = models.ForeignKey(
        Invoice, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )

    class Meta:
        db_table = "activities"
        ordering = ["-activity_at", "-created_at"]


class Note(ArchivableModel):
    title = models.CharField(max_length=255, blank=True, default="")
    body = models.TextField()
    is_internal = models.BooleanField(default=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="notes"
    )
    lead = models.ForeignKey(
        Lead, null=True, blank=True, on_delete=models.CASCADE, related_name="lead_notes"
    )
    customer = models.ForeignKey(
        Customer, null=True, blank=True, on_delete=models.CASCADE, related_name="customer_notes"
    )
    project = models.ForeignKey(
        Project, null=True, blank=True, on_delete=models.CASCADE, related_name="project_notes"
    )

    class Meta:
        db_table = "notes"
        ordering = ["-created_at"]


class TicketPriorityChoices(models.TextChoices):
    LOW = "LOW", "Low"
    MEDIUM = "MEDIUM", "Medium"
    HIGH = "HIGH", "High"
    URGENT = "URGENT", "Urgent"


class TicketStatusChoices(models.TextChoices):
    OPEN = "OPEN", "Open"
    IN_PROGRESS = "IN_PROGRESS", "In Progress"
    WAITING_ON_CUSTOMER = "WAITING_ON_CUSTOMER", "Waiting on Customer"
    RESOLVED = "RESOLVED", "Resolved"
    CLOSED = "CLOSED", "Closed"


class Ticket(ArchivableModel):
    ticket_number = models.CharField(max_length=40, unique=True, db_index=True)
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name="tickets"
    )
    project = models.ForeignKey(
        Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="tickets"
    )
    subject = models.CharField(max_length=255)
    description = models.TextField()
    priority = models.CharField(
        max_length=20,
        choices=TicketPriorityChoices.choices,
        default=TicketPriorityChoices.MEDIUM,
        db_index=True,
    )
    status = models.CharField(
        max_length=25,
        choices=TicketStatusChoices.choices,
        default=TicketStatusChoices.OPEN,
        db_index=True,
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_tickets",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_tickets"
    )

    class Meta:
        db_table = "tickets"
        ordering = ["-created_at"]


class TicketMessage(TimeStampedUUIDModel):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="messages"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="ticket_messages"
    )
    body = models.TextField()
    is_internal = models.BooleanField(default=False)

    class Meta:
        db_table = "ticketmessages"
        ordering = ["created_at"]

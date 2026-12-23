from rest_framework import generics

from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService
from common.permissions import HasModulePermission

from .models import Activity, Note, Ticket, TicketMessage
from .serializers import ActivitySerializer, NoteSerializer, TicketMessageSerializer, TicketSerializer


class ActivityListCreateView(generics.ListCreateAPIView):
    queryset = Activity.objects.select_related("created_by", "lead", "customer", "deal", "project", "invoice").all()
    serializer_class = ActivitySerializer
    filterset_fields = ["activity_type", "lead", "customer", "deal", "project", "invoice"]
    search_fields = ["subject", "description"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("communication.view")()]
        return [HasModulePermission("communication.manage")()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class NoteListCreateView(generics.ListCreateAPIView):
    serializer_class = NoteSerializer
    filterset_fields = ["lead", "customer", "project", "is_internal"]

    def get_queryset(self):
        qs = Note.objects.filter(is_archived=False).select_related("author")
        if self.request.user.role == "CLIENT":
            qs = qs.filter(is_internal=False)
        return qs

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("communication.view")()]
        return [HasModulePermission("communication.manage")()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class TicketListCreateView(generics.ListCreateAPIView):
    queryset = Ticket.objects.filter(is_archived=False).select_related("customer", "project", "assigned_to").prefetch_related("messages")
    serializer_class = TicketSerializer
    filterset_fields = ["customer", "project", "status", "priority", "assigned_to"]
    search_fields = ["ticket_number", "subject", "description"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("communication.view")()]
        return [HasModulePermission("communication.manage")()]

    def perform_create(self, serializer):
        count = Ticket.objects.count() + 1
        ticket = serializer.save(created_by=self.request.user, ticket_number=f"TKT-{count:05d}")
        if ticket.assigned_to:
            NotificationService.notify(
                ticket.assigned_to,
                title=f"Ticket assigned: {ticket.ticket_number}",
                message=f"Ticket '{ticket.subject}' was assigned to you.",
                notification_type=NotificationTypeChoices.TICKET_CREATED,
                related_entity_type="Ticket",
                related_entity_id=str(ticket.id),
                actor=self.request.user,
            )
        else:
            NotificationService.notify_roles(
                title=f"New support ticket: {ticket.ticket_number}",
                message=f"New ticket '{ticket.subject}' ({ticket.priority}).",
                notification_type=NotificationTypeChoices.TICKET_CREATED,
                related_entity_type="Ticket",
                related_entity_id=str(ticket.id),
                actor=self.request.user,
            )


class TicketDetailView(generics.RetrieveUpdateAPIView):
    queryset = Ticket.objects.filter(is_archived=False).select_related("customer", "project").prefetch_related("messages")
    serializer_class = TicketSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("communication.view")()]
        return [HasModulePermission("communication.manage")()]


class TicketMessageListCreateView(generics.ListCreateAPIView):
    serializer_class = TicketMessageSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("communication.view")()]
        return [HasModulePermission("communication.manage")()]

    def get_queryset(self):
        qs = TicketMessage.objects.filter(ticket_id=self.kwargs["ticket_id"]).select_related("sender")
        if self.request.user.role == "CLIENT":
            qs = qs.filter(is_internal=False)
        return qs

    def perform_create(self, serializer):
        ticket = generics.get_object_or_404(Ticket, pk=self.kwargs["ticket_id"], is_archived=False)
        msg = serializer.save(ticket=ticket, sender=self.request.user)
        NotificationService.notify_many(
            [ticket.assigned_to, ticket.created_by],
            title=f"New reply on {ticket.ticket_number}",
            message=msg.message[:180],
            notification_type=NotificationTypeChoices.TICKET_REPLY,
            related_entity_type="Ticket",
            related_entity_id=str(ticket.id),
            actor=self.request.user,
        )

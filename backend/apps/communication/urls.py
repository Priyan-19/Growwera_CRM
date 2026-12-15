from django.urls import path

from .views import (
    ActivityListCreateView,
    NoteListCreateView,
    TicketDetailView,
    TicketListCreateView,
    TicketMessageListCreateView,
)

urlpatterns = [
    path("activities/", ActivityListCreateView.as_view(), name="activity-list-create"),
    path("notes/", NoteListCreateView.as_view(), name="note-list-create"),
    path("tickets/", TicketListCreateView.as_view(), name="ticket-list-create"),
    path("tickets/<uuid:pk>/", TicketDetailView.as_view(), name="ticket-detail"),
    path("tickets/<uuid:ticket_id>/messages/", TicketMessageListCreateView.as_view(), name="ticket-message-list-create"),
]

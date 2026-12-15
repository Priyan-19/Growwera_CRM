from django.urls import path

from .views import (
    TaskCommentListCreateView,
    TaskDetailView,
    TaskListCreateView,
    TimeEntryListCreateView,
)

urlpatterns = [
    path("time-entries/", TimeEntryListCreateView.as_view(), name="time-entry-list-create"),
    path("", TaskListCreateView.as_view(), name="task-list-create"),
    path("<uuid:pk>/", TaskDetailView.as_view(), name="task-detail"),
    path("<uuid:task_id>/comments/", TaskCommentListCreateView.as_view(), name="task-comment-list-create"),
]

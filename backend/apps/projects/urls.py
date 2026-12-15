from django.urls import path

from .views import (
    DeliverableReviewView,
    ProjectApplyTemplateView,
    ProjectDeliverableListCreateView,
    ProjectDetailView,
    ProjectListCreateView,
    ProjectMemberListCreateView,
    ProjectMilestoneListCreateView,
    ProjectTemplateListCreateView,
    ProjectTemplatePreviewView,
)

urlpatterns = [
    path("templates/", ProjectTemplateListCreateView.as_view(), name="project-template-list-create"),
    path("templates/<uuid:pk>/preview/", ProjectTemplatePreviewView.as_view(), name="project-template-preview"),
    path("deliverables/<uuid:pk>/review/", DeliverableReviewView.as_view(), name="deliverable-review"),
    path("", ProjectListCreateView.as_view(), name="project-list-create"),
    path("<uuid:pk>/", ProjectDetailView.as_view(), name="project-detail"),
    path("<uuid:pk>/apply-template/", ProjectApplyTemplateView.as_view(), name="project-apply-template"),
    path("<uuid:project_id>/milestones/", ProjectMilestoneListCreateView.as_view(), name="project-milestone-list-create"),
    path("<uuid:project_id>/members/", ProjectMemberListCreateView.as_view(), name="project-member-list-create"),
    path("<uuid:project_id>/deliverables/", ProjectDeliverableListCreateView.as_view(), name="project-deliverable-list-create"),
]

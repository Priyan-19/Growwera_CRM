from django.urls import path

from .views import (
    AttendanceListCreateView,
    DepartmentListCreateView,
    EmployeeDetailView,
    EmployeeListCreateView,
    EmployeeSalaryListCreateView,
    LeaveRequestListCreateView,
    LeaveReviewView,
)

urlpatterns = [
    path("departments/", DepartmentListCreateView.as_view(), name="department-list-create"),
    path("attendance/", AttendanceListCreateView.as_view(), name="attendance-list-create"),
    path("leaves/", LeaveRequestListCreateView.as_view(), name="leave-list-create"),
    path("leaves/<uuid:pk>/review/", LeaveReviewView.as_view(), name="leave-review"),
    path("salaries/", EmployeeSalaryListCreateView.as_view(), name="salary-list-create"),
    path("", EmployeeListCreateView.as_view(), name="employee-list-create"),
    path("<uuid:pk>/", EmployeeDetailView.as_view(), name="employee-detail"),
]

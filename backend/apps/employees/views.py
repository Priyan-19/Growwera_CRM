from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import AuditService
from apps.notifications.models import NotificationTypeChoices
from apps.notifications.services import NotificationService
from common.permissions import HasModulePermission, IsOwner

from .models import Attendance, Department, Employee, EmployeeSalary, LeaveRequest, LeaveStatusChoices
from .serializers import (
    AttendanceSerializer,
    DepartmentSerializer,
    EmployeeSalarySerializer,
    EmployeeSerializer,
    LeaveRequestSerializer,
)


class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.filter(is_archived=False)
    serializer_class = DepartmentSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("employees.view")()]
        return [HasModulePermission("employees.manage")()]


class EmployeeListCreateView(generics.ListCreateAPIView):
    queryset = Employee.objects.filter(is_archived=False).select_related("department", "user")
    serializer_class = EmployeeSerializer
    filterset_fields = ["department", "employment_status"]
    search_fields = ["employee_code", "first_name", "last_name", "email", "designation"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("employees.view")()]
        return [HasModulePermission("employees.manage")()]

    def perform_create(self, serializer):
        emp = serializer.save()
        AuditService.record(
            action="EMPLOYEE_CREATED",
            entity_type="Employee",
            entity_id=str(emp.id),
            actor=self.request.user,
            changes={"employee_code": emp.employee_code},
            request=self.request,
        )


class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.filter(is_archived=False).select_related("department", "user")
    serializer_class = EmployeeSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("employees.view")()]
        return [HasModulePermission("employees.manage")()]

    def perform_destroy(self, instance):
        instance.archive()


class AttendanceListCreateView(generics.ListCreateAPIView):
    queryset = Attendance.objects.select_related("employee").all()
    serializer_class = AttendanceSerializer
    filterset_fields = ["employee", "date", "status"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("employees.view")()]
        return [HasModulePermission("employees.manage")()]


class LeaveRequestListCreateView(generics.ListCreateAPIView):
    queryset = LeaveRequest.objects.select_related("employee", "reviewed_by").all()
    serializer_class = LeaveRequestSerializer
    filterset_fields = ["employee", "status", "leave_type"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("employees.view")()]
        return [HasModulePermission("employees.manage")()]

    def perform_create(self, serializer):
        leave = serializer.save()
        NotificationService.notify_roles(
            title=f"Leave request: {leave.employee.first_name} {leave.employee.last_name}",
            message=f"{leave.leave_type} leave requested from {leave.start_date} to {leave.end_date}.",
            notification_type=NotificationTypeChoices.LEAVE_REQUEST,
            related_entity_type="LeaveRequest",
            related_entity_id=str(leave.id),
            actor=self.request.user,
        )


class LeaveReviewView(APIView):
    permission_classes = [HasModulePermission("employees.manage")]

    def post(self, request, pk):
        leave = generics.get_object_or_404(LeaveRequest, pk=pk)
        new_status = request.data.get("status")
        if new_status not in (LeaveStatusChoices.APPROVED, LeaveStatusChoices.REJECTED):
            return Response({"detail": "Status must be APPROVED or REJECTED."}, status=status.HTTP_400_BAD_REQUEST)
        leave.status = new_status
        leave.reviewed_by = request.user
        leave.save(update_fields=["status", "reviewed_by", "updated_at"])
        if leave.employee and leave.employee.user:
            NotificationService.notify(
                leave.employee.user,
                title=f"Leave request {new_status.lower()}",
                message=f"Your {leave.leave_type} leave ({leave.start_date} to {leave.end_date}) was {new_status.lower()}.",
                notification_type=NotificationTypeChoices.LEAVE_STATUS,
                related_entity_type="LeaveRequest",
                related_entity_id=str(leave.id),
                actor=request.user,
            )
        return Response(LeaveRequestSerializer(leave).data, status=status.HTTP_200_OK)


class EmployeeSalaryListCreateView(generics.ListCreateAPIView):
    """Restricted strictly to OWNER or employees.manage_salary permission."""

    queryset = EmployeeSalary.objects.select_related("employee").all()
    serializer_class = EmployeeSalarySerializer
    permission_classes = [IsOwner | HasModulePermission("employees.manage_salary")]
    filterset_fields = ["employee"]

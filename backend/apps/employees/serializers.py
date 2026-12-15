from rest_framework import serializers

from .models import Attendance, Department, Employee, EmployeeSalary, LeaveRequest


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ("id", "name", "description", "created_at")
        read_only_fields = ("id", "created_at")


class EmployeeSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Employee
        fields = (
            "id",
            "employee_code",
            "first_name",
            "last_name",
            "email",
            "phone",
            "department",
            "department_name",
            "designation",
            "employment_status",
            "joining_date",
            "work_schedule",
            "user",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class AttendanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.first_name", read_only=True)

    class Meta:
        model = Attendance
        fields = ("id", "employee", "employee_name", "date", "status", "check_in", "check_out", "notes", "created_at")
        read_only_fields = ("id", "created_at")


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.first_name", read_only=True)

    class Meta:
        model = LeaveRequest
        fields = (
            "id",
            "employee",
            "employee_name",
            "leave_type",
            "start_date",
            "end_date",
            "reason",
            "status",
            "reviewed_by",
            "created_at",
        )
        read_only_fields = ("id", "reviewed_by", "created_at")


class EmployeeSalarySerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeSalary
        fields = ("id", "employee", "base_salary", "currency", "effective_from", "notes", "created_at")
        read_only_fields = ("id", "created_at")

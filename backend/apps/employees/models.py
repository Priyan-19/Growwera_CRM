from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.models import ArchivableModel, TimeStampedUUIDModel


class Department(ArchivableModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "departments"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class EmploymentStatusChoices(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    ON_LEAVE = "ON_LEAVE", "On Leave"
    RESIGNED = "RESIGNED", "Resigned"
    TERMINATED = "TERMINATED", "Terminated"


class Employee(ArchivableModel):
    employee_code = models.CharField(max_length=40, unique=True, db_index=True)
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120, blank=True, default="")
    email = models.EmailField(unique=True, db_index=True)
    phone = models.CharField(max_length=40, blank=True, default="")
    department = models.ForeignKey(
        Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="employees"
    )
    designation = models.CharField(max_length=120, blank=True, default="")
    employment_status = models.CharField(
        max_length=20,
        choices=EmploymentStatusChoices.choices,
        default=EmploymentStatusChoices.ACTIVE,
        db_index=True,
    )
    joining_date = models.DateField(null=True, blank=True)
    work_schedule = models.CharField(max_length=120, default="Mon-Fri 09:30-18:30")
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="employee_profile",
    )

    class Meta:
        db_table = "employees"
        ordering = ["first_name", "last_name"]

    def __str__(self) -> str:
        return f"{self.employee_code} — {self.first_name} {self.last_name}".strip()


class AttendanceStatusChoices(models.TextChoices):
    PRESENT = "PRESENT", "Present"
    ABSENT = "ABSENT", "Absent"
    HALF_DAY = "HALF_DAY", "Half Day"
    REMOTE = "REMOTE", "Remote"
    HOLIDAY = "HOLIDAY", "Holiday"


class Attendance(TimeStampedUUIDModel):
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="attendance_records"
    )
    date = models.DateField(db_index=True)
    status = models.CharField(
        max_length=20,
        choices=AttendanceStatusChoices.choices,
        default=AttendanceStatusChoices.PRESENT,
    )
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "attendance"
        unique_together = ("employee", "date")
        ordering = ["-date"]


class LeaveTypeChoices(models.TextChoices):
    CASUAL = "CASUAL", "Casual"
    SICK = "SICK", "Sick"
    EARNED = "EARNED", "Earned"
    UNPAID = "UNPAID", "Unpaid"


class LeaveStatusChoices(models.TextChoices):
    PENDING = "PENDING", "Pending"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"
    CANCELLED = "CANCELLED", "Cancelled"


class LeaveRequest(TimeStampedUUIDModel):
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="leave_requests"
    )
    leave_type = models.CharField(
        max_length=20, choices=LeaveTypeChoices.choices, default=LeaveTypeChoices.CASUAL
    )
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=LeaveStatusChoices.choices,
        default=LeaveStatusChoices.PENDING,
        db_index=True,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_leaves",
    )

    class Meta:
        db_table = "leaverequests"
        ordering = ["-created_at"]


class EmployeeSalary(TimeStampedUUIDModel):
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="salary_records"
    )
    base_salary = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )
    currency = models.CharField(max_length=10, default="INR")
    effective_from = models.DateField()
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "salaryrecords"
        ordering = ["-effective_from"]

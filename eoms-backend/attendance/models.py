from django.db import models
from django.conf import settings
from core.models import BaseModel

class AttendanceRecord(BaseModel):
    STATUS_CHOICES = (
        ("Present", "Present"),
        ("Work From Home", "Work From Home"),
        ("On Leave", "On Leave"),
        ("Absent", "Absent"),
        ("Half Day", "Half Day"),
    )

    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attendance_records")
    date = models.DateField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Present")
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    working_hours = models.FloatField(default=0.0)
    overtime_hours = models.FloatField(default=0.0)
    is_late = models.BooleanField(default=False)
    is_early_exit = models.BooleanField(default=False)
    remarks = models.TextField(blank=True)

    class Meta:
        db_table = "attendance_record"
        ordering = ["-date", "-created_at"]
        unique_together = ("employee", "date")

    def __str__(self):
        return f"{self.employee.email} - {self.date} - {self.status}"

class LeaveRequest(BaseModel):
    LEAVE_TYPE_CHOICES = (
        ("Casual", "Casual"),
        ("Sick", "Sick"),
        ("Earned", "Earned"),
        ("Unpaid", "Unpaid"),
    )

    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )

    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="leave_requests")
    leave_type = models.CharField(max_length=50, choices=LEAVE_TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    days_count = models.IntegerField()
    reason = models.TextField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Pending")
    rejection_reason = models.TextField(blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_leaves"
    )

    class Meta:
        db_table = "attendance_leaverequest"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee.email} - {self.leave_type} - {self.status}"

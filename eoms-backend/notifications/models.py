from django.db import models
from django.conf import settings
from core.models import BaseModel

class Notification(BaseModel):
    title = models.CharField(max_length=255)
    message = models.TextField()
    type = models.CharField(max_length=50)  # e.g., 'drawing_approved', 'payslip_generated'
    module = models.CharField(max_length=50)  # e.g., 'drawings', 'payroll', 'employees'
    priority = models.CharField(
        max_length=20,
        choices=[('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High')],
        default='MEDIUM'
    )
    reference_id = models.CharField(max_length=100, null=True, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = "notifications_notification"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} — {self.user.email}"

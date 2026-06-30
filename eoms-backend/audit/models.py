import uuid
from django.db import models
from django.conf import settings

class AuditLog(models.Model):
    ACTION_CHOICES = (
        ("Login", "Login"),
        ("Logout", "Logout"),
        ("Create", "Create"),
        ("Update", "Update"),
        ("Delete", "Delete"),
        ("Approval", "Approval"),
        ("Rejection", "Rejection"),
        ("Password Change", "Password Change"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
        db_index=True,
    )
    action = models.CharField(max_length=50, choices=ACTION_CHOICES, db_index=True)
    module = models.CharField(max_length=50, db_index=True)
    entity_id = models.CharField(max_length=100, null=True, blank=True)
    previous_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = "audit_log"
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["user", "module", "timestamp"], name="audit_log_user_mod_time_idx"),
        ]

    def __str__(self):
        user_email = self.user.email if self.user else "System"
        return f"{user_email} | {self.action} | {self.module} at {self.timestamp}"

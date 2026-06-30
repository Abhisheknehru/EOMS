from django.db import models
from django.conf import settings
from core.models import BaseModel
from projects.models import Project
from masters.models import DrawingCategory

class ProductionEntry(BaseModel):
    STATUS_CHOICES = (
        ("Draft", "Draft"),
        ("Submitted", "Submitted"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="production_entries"
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="production_entries"
    )
    drawing_category = models.ForeignKey(
        DrawingCategory,
        on_delete=models.CASCADE,
        related_name="production_entries"
    )
    date = models.DateField()
    quantity = models.IntegerField()
    tonnage = models.FloatField()
    remarks = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default="Submitted"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_production_entries"
    )
    rejection_reason = models.TextField(blank=True, default="")

    class Meta:
        db_table = "production_entry"
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.employee.email} - {self.project.code} - {self.tonnage} Tons ({self.status})"

from django.db import models
from django.conf import settings
from core.models import BaseModel

class Project(BaseModel):
    STATUS_CHOICES = (
        ("Active", "Active"),
        ("At Risk", "At Risk"),
        ("Completed", "Completed"),
        ("On Hold", "On Hold"),
        ("Planned", "Planned"),
    )

    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    client = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Planned")
    budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    spent = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, default=0.0)

    class Meta:
        db_table = "projects_project"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.code} - {self.name}"

class ProjectAssignment(BaseModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="assignments")
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="project_assignments")
    role = models.CharField(max_length=100)
    allocation_percentage = models.IntegerField()
    assigned_date = models.DateField(auto_now_add=True)

    class Meta:
        db_table = "projects_assignment"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee.email} assigned to {self.project.code} as {self.role}"

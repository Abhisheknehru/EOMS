from rest_framework import serializers
from django.contrib.auth import get_user_model
from projects.models import Project, ProjectAssignment

User = get_user_model()

class ProjectSerializer(serializers.ModelSerializer):
    priority = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()
    milestones = serializers.SerializerMethodField()
    tasks = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id",
            "code",
            "name",
            "client",
            "budget",
            "spent",
            "start_date",
            "end_date",
            "status",
            "priority",
            "progress",
            "milestones",
            "tasks",
        ]

    def get_priority(self, obj):
        # Default choices based on status
        if obj.status == "At Risk":
            return "Critical"
        elif obj.status == "Active":
            return "High"
        return "Medium"

    def get_progress(self, obj):
        if obj.status == "Completed":
            return 100
        return 35  # Return a default progress percentage

    def get_milestones(self, obj):
        # Default milestones for demonstration
        return [
            {"id": f"m1-{obj.id}", "name": "Kickoff & Design Basis", "due_date": str(obj.start_date), "is_completed": True},
            {"id": f"m2-{obj.id}", "name": "Detailed Drawing Submission", "due_date": str(obj.end_date), "is_completed": False},
        ]

    def get_tasks(self, obj):
        return {"total": 12, "completed": 4, "in_progress": 5, "pending": 3}

class ProjectAssignmentSerializer(serializers.ModelSerializer):
    project_id = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(), source="project"
    )
    employee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="employee"
    )

    class Meta:
        model = ProjectAssignment
        fields = [
            "id",
            "project_id",
            "employee_id",
            "role",
            "allocation_percentage",
            "assigned_date",
        ]

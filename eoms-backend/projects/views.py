from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from projects.models import Project, ProjectAssignment
from projects.serializers import ProjectSerializer, ProjectAssignmentSerializer

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        project = serializer.save()
        try:
            from notifications.utils import notify_all_admins
            notify_all_admins(
                title="🏗 New Project Assigned",
                message=f"New project '{project.name}' ({project.code}) created.",
                notification_type="project_created",
                module="projects",
                reference_id=str(project.id)
            )
        except Exception:
            pass

    def get_queryset(self):
        user = self.request.user
        qs = Project.objects.all()
        
        global_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Document Controller"]
        if user.is_superuser or any(user.has_role(role) for role in global_roles):
            return qs
            
        if user.has_role("Section Manager"):
            # Projects where any employee in the manager's section is assigned
            if hasattr(user, "employee_profile") and user.employee_profile.section:
                return qs.filter(
                    Q(assignments__employee=user) | 
                    Q(assignments__employee__employee_profile__section=user.employee_profile.section)
                ).distinct()
                
        # Project Managers, Checkers, Draftsmen only see projects they are assigned to
        return qs.filter(assignments__employee=user).distinct()

class ProjectAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectAssignmentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        assignment = serializer.save()
        try:
            from notifications.utils import create_notification
            create_notification(
                user=assignment.employee,
                title="🏗 Project Assigned",
                message=f"You have been assigned to project '{assignment.project.name}' as {assignment.role}.",
                notification_type="project_assigned",
                module="projects",
                reference_id=str(assignment.project.id)
            )
        except Exception:
            pass

    def get_queryset(self):
        user = self.request.user
        qs = ProjectAssignment.objects.all()
        
        global_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Document Controller"]
        if user.is_superuser or any(user.has_role(role) for role in global_roles):
            return qs
            
        # For simplicity, if not global, they only see their own assignments, OR we can fetch allowed_projects
        # But for assignments, let's just let them see assignments for projects they can see.
        
        allowed_projects_qs = Project.objects.filter(assignments__employee=user)
        if user.has_role("Section Manager") and hasattr(user, "employee_profile") and user.employee_profile.section:
            allowed_projects_qs = Project.objects.filter(
                Q(assignments__employee=user) | 
                Q(assignments__employee__employee_profile__section=user.employee_profile.section)
            )
            
        return qs.filter(project__in=allowed_projects_qs).distinct()

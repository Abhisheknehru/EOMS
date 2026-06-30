from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from projects.models import Project, ProjectAssignment
from projects.serializers import ProjectSerializer, ProjectAssignmentSerializer

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

class ProjectAssignmentViewSet(viewsets.ModelViewSet):
    queryset = ProjectAssignment.objects.all()
    serializer_class = ProjectAssignmentSerializer
    permission_classes = [IsAuthenticated]

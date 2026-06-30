from django.urls import path, include
from rest_framework.routers import DefaultRouter
from projects.views import ProjectViewSet, ProjectAssignmentViewSet

app_name = "projects"

router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")
router.register("assignments", ProjectAssignmentViewSet, basename="assignment")

urlpatterns = [
    path("", include(router.urls)),
]

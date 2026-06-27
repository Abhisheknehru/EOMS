"""
API v1 URL router.

Sprint 0: Only authentication routes.
Future sprints will add their routers here under their respective prefixes.
"""
from django.urls import include, path

urlpatterns = [
    # ── Authentication ─────────────────────────────────────────────────────
    path("auth/", include("users.urls", namespace="users")),

    # ── Future modules (uncomment as each sprint is complete) ──────────────
    # path("employees/", include("employees.urls", namespace="employees")),
    # path("departments/", include("departments.urls", namespace="departments")),
    # path("projects/", include("projects.urls", namespace="projects")),
    # path("attendance/", include("attendance.urls", namespace="attendance")),
    # path("production/", include("production.urls", namespace="production")),
    # path("documents/", include("documents.urls", namespace="documents")),
    # path("rbac/", include("rbac.urls", namespace="rbac")),
]

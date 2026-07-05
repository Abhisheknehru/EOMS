"""
API v1 URL router.

Sprint 0: Only authentication routes.
Future sprints will add their routers here under their respective prefixes.
"""
from django.urls import include, path

urlpatterns = [
    # ── Authentication ─────────────────────────────────────────────────────
    path("auth/", include("users.urls", namespace="users")),

    # ── Sprint 1: Masters & Employees ──────────────────────────────────────
    path("masters/", include("masters.urls", namespace="masters")),
    path("employees/", include("employees.urls", namespace="employees")),

    # ── Sprint 2: Projects, Attendance, Payroll ──────────────────────────
    path("projects/", include("projects.urls", namespace="projects")),
    path("attendance/", include("attendance.urls", namespace="attendance")),
    path("payroll/", include("payroll.urls", namespace="payroll")),

    path("production/", include("production.urls", namespace="production")),
    path("documents/", include("documents.urls", namespace="documents")),
    path("settings/", include("settings.urls", namespace="settings")),
    path("audit/", include("audit.urls", namespace="audit")),
    path("dashboard/", include("dashboard.urls", namespace="dashboard")),
    path("reports/", include("reports.urls", namespace="reports")),
    path("notifications/", include("notifications.urls", namespace="notifications")),
]

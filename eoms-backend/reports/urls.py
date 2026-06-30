from django.urls import path
from reports.views import (
    EmployeeReportView,
    AttendanceReportView,
    LeaveReportView,
    ProjectReportView,
    ProductionReportView,
    DocumentRevisionReportView,
    RevisionBillingReportView,
    ProductivityReportView,
)

app_name = "reports"

urlpatterns = [
    path("employees/", EmployeeReportView.as_view(), name="employees"),
    path("attendance/", AttendanceReportView.as_view(), name="attendance"),
    path("leaves/", LeaveReportView.as_view(), name="leaves"),
    path("projects/", ProjectReportView.as_view(), name="projects"),
    path("production/", ProductionReportView.as_view(), name="production"),
    path("revisions/", DocumentRevisionReportView.as_view(), name="revisions"),
    path("billing/", RevisionBillingReportView.as_view(), name="billing"),
    path("productivity/", ProductivityReportView.as_view(), name="productivity"),
]

from django.urls import path
from dashboard.views import AdminDashboardView, ManagerDashboardView, EmployeeDashboardView

app_name = "dashboard"

urlpatterns = [
    path("admin/", AdminDashboardView.as_view(), name="admin-dashboard"),
    path("manager/", ManagerDashboardView.as_view(), name="manager-dashboard"),
    path("employee/", EmployeeDashboardView.as_view(), name="employee-dashboard"),
]

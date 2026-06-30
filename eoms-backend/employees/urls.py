from django.urls import path

from employees.views import EmployeeDetailView, EmployeeListCreateView, EmployeeToggleStatusView

app_name = "employees"

urlpatterns = [
    path("", EmployeeListCreateView.as_view(), name="employee-list"),
    path("<uuid:user_id>/", EmployeeDetailView.as_view(), name="employee-detail"),
    path("<uuid:user_id>/toggle-status/", EmployeeToggleStatusView.as_view(), name="employee-toggle"),
]

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
import datetime

from projects.models import Project, ProjectAssignment
from attendance.models import AttendanceRecord
from production.models import ProductionEntry
from rbac.models import Role, UserRole

User = get_user_model()

class DashboardTests(APITestCase):
    def setUp(self):
        # Create roles
        self.admin_role = Role.objects.create(name="Admin")
        self.manager_role = Role.objects.create(name="Manager")
        self.employee_role = Role.objects.create(name="Draftsman")
        
        # Create users
        self.admin = User.objects.create_user(
            email="admin@eoms.local",
            password="AdminPass@123",
            first_name="Admin",
            last_name="User"
        )
        UserRole.objects.create(user=self.admin, role=self.admin_role)

        self.manager = User.objects.create_user(
            email="manager@eoms.local",
            password="ManagerPass@123",
            first_name="Manager",
            last_name="User"
        )
        UserRole.objects.create(user=self.manager, role=self.manager_role)

        self.employee = User.objects.create_user(
            email="draft@eoms.local",
            password="DraftPass@123",
            first_name="Draft",
            last_name="User"
        )
        UserRole.objects.create(user=self.employee, role=self.employee_role)

        # Tokens
        self.admin_token = str(RefreshToken.for_user(self.admin).access_token)
        self.manager_token = str(RefreshToken.for_user(self.manager).access_token)
        self.employee_token = str(RefreshToken.for_user(self.employee).access_token)

    def test_admin_dashboard_response(self):
        url = reverse("dashboard:admin-dashboard")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.admin_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("kpis", response.data)
        self.assertIn("total_employees", response.data["kpis"])

    def test_manager_dashboard_response(self):
        url = reverse("dashboard:manager-dashboard")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.manager_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("team_size", response.data["kpis"])

    def test_employee_dashboard_response(self):
        url = reverse("dashboard:employee-dashboard")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.employee_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("today_attendance", response.data)

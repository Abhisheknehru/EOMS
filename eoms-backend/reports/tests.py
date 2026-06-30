from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from rbac.models import Role, UserRole

User = get_user_model()

class ReportsTests(APITestCase):
    def setUp(self):
        # Create roles
        self.admin_role = Role.objects.create(name="Admin")
        self.employee_role = Role.objects.create(name="Draftsman")
        
        # Create users
        self.admin = User.objects.create_user(
            email="admin@eoms.local",
            password="AdminPass@123",
            first_name="Admin",
            last_name="User"
        )
        UserRole.objects.create(user=self.admin, role=self.admin_role)

        self.employee = User.objects.create_user(
            email="draft@eoms.local",
            password="DraftPass@123",
            first_name="Draft",
            last_name="User"
        )
        UserRole.objects.create(user=self.employee, role=self.employee_role)

        self.admin_token = str(RefreshToken.for_user(self.admin).access_token)

    def test_employees_report_json(self):
        url = reverse("reports:employees")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.admin_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)

    def test_employees_report_csv_export(self):
        url = reverse("reports:employees") + "?export=csv"
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.admin_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "text/csv")
        self.assertTrue(response.has_header("Content-Disposition"))

    def test_attendance_report_json(self):
        url = reverse("reports:attendance")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.admin_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

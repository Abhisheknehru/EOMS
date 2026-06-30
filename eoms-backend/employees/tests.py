from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from employees.models import Employee
from masters.models import Department, Section
from rbac.models import Role

User = get_user_model()

class EmployeeAPITests(APITestCase):
    """Test suite for Employee profile and details endpoints."""

    def setUp(self):
        # Create user
        self.admin = User.objects.create_superuser(
            email="admin@eoms.local",
            password="AdminPass@123",
            first_name="Ad",
            last_name="Min",
        )
        self.token = str(RefreshToken.for_user(self.admin).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")

        # Setup lookup items
        self.dept = Department.objects.create(code="ENG", name="Engineering")
        self.sec = Section.objects.create(code="CIV", name="Civil")
        self.role = Role.objects.create(code="DETAILER", name="Detailer")

    def test_employee_list_and_create(self):
        """Verify list and creation of employees."""
        # Initial employee creation
        payload = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@eoms.local",
            "employee_code": "EOMS-1002",
            "phone_number": "1234567890",
            "department": "Engineering",
            "section": "Civil",
            "role": "Detailer"
        }
        response = self.client.post("/api/v1/employees/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user_id = response.data["id"]

        # List employees
        response = self.client.get("/api/v1/employees/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # StandardResultsPagination wraps response in "results"
        self.assertGreaterEqual(len(response.data["results"]), 1)

        # Retrieve detailed view
        response = self.client.get(f"/api/v1/employees/{user_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["employee_code"], "EOMS-1002")

    def test_employee_update(self):
        """Verify patch updates for employee profile fields."""
        payload = {
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@eoms.local",
            "employee_code": "EOMS-1003",
            "department": "Engineering",
            "section": "Civil",
            "role": "Detailer"
        }
        create_res = self.client.post("/api/v1/employees/", payload, format="json")
        user_id = create_res.data["id"]

        # Patch update
        patch_payload = {
            "first_name": "Jane Modified",
            "employee_code": "EOMS-1003-MOD"
        }
        response = self.client.patch(f"/api/v1/employees/{user_id}/", patch_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "Jane Modified")
        self.assertEqual(response.data["employee_code"], "EOMS-1003-MOD")

    def test_employee_toggle_status(self):
        """Verify active status of employee user account is flipped."""
        payload = {
            "first_name": "Bob",
            "last_name": "Johnson",
            "email": "bob.johnson@eoms.local",
            "employee_code": "EOMS-1004",
            "department": "Engineering",
            "section": "Civil",
            "role": "Detailer"
        }
        create_res = self.client.post("/api/v1/employees/", payload, format="json")
        user_id = create_res.data["id"]

        # Active state initially True
        user = User.objects.get(id=user_id)
        self.assertTrue(user.is_active)

        # Toggle status
        response = self.client.post(f"/api/v1/employees/{user_id}/toggle-status/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        user.refresh_from_db()
        self.assertFalse(user.is_active)

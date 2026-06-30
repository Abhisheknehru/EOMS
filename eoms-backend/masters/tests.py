from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from masters.models import Department, Section, DrawingCategory
from rbac.models import Role

User = get_user_model()

class MastersAPITests(APITestCase):
    """Test suite for Masters data lookup endpoints."""

    def setUp(self):
        # Create standard user
        self.user = User.objects.create_user(
            email="manager@eoms.local",
            password="ManagerPass@123",
            first_name="Manage",
            last_name="R",
        )
        self.token = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")

    def test_department_crud(self):
        """Verify Department list, create, retrieve, update, delete."""
        # Create
        response = self.client.post("/api/v1/masters/departments/", {
            "code": "DEP-ENG",
            "name": "Engineering Department"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        dep_id = response.data["id"]

        # List
        response = self.client.get("/api/v1/masters/departments/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

        # Retrieve
        response = self.client.get(f"/api/v1/masters/departments/{dep_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Engineering Department")

        # Update
        response = self.client.patch(f"/api/v1/masters/departments/{dep_id}/", {
            "name": "Engineering & Development"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Engineering & Development")

        # Delete
        response = self.client.delete(f"/api/v1/masters/departments/{dep_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_section_crud(self):
        """Verify Section endpoints."""
        response = self.client.post("/api/v1/masters/sections/", {
            "code": "SEC-CIV",
            "name": "Civil Details"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        sec_id = response.data["id"]

        response = self.client.get(f"/api/v1/masters/sections/{sec_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(f"/api/v1/masters/sections/{sec_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_drawing_category_crud(self):
        """Verify DrawingCategory endpoints."""
        response = self.client.post("/api/v1/masters/drawing-categories/", {
            "code": "DRW-ARC-01",
            "name": "Architectural Layout"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        cat_id = response.data["id"]

        response = self.client.get(f"/api/v1/masters/drawing-categories/{cat_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(f"/api/v1/masters/drawing-categories/{cat_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_role_crud(self):
        """Verify Role lookup endpoints."""
        # Create
        response = self.client.post("/api/v1/masters/roles/", {
            "code": "TEST-SUPERVISOR",
            "name": "Test Supervisor",
            "description": "Supervisor Role"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        role_id = response.data["id"]

        # Retrieve
        response = self.client.get(f"/api/v1/masters/roles/{role_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Delete
        response = self.client.delete(f"/api/v1/masters/roles/{role_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

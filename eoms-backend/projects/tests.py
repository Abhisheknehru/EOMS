from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from projects.models import Project, ProjectAssignment
import datetime

User = get_user_model()

class ProjectAPITests(APITestCase):
    """Test suite for Project and Project Assignment management endpoints."""

    def setUp(self):
        # Create users
        self.admin = User.objects.create_superuser(
            email="admin@eoms.local",
            password="AdminPass@123",
            first_name="Ad",
            last_name="Min",
        )
        self.draftsman = User.objects.create_user(
            email="draftsman@eoms.local",
            password="DraftsmanPass@123",
            first_name="Drafts",
            last_name="Man",
        )
        self.token = str(RefreshToken.for_user(self.admin).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")

    def test_project_crud(self):
        """Verify project creation, listing, details retrieve, updates, and deletion."""
        payload = {
            "code": "PRJ-MARS-001",
            "name": "Mars Habitat Plan",
            "client": "NASA",
            "start_date": "2026-07-01",
            "end_date": "2027-06-30",
            "status": "Planned",
            "budget": "150000.00"
        }
        # Create
        response = self.client.post("/api/v1/projects/projects/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        project_id = response.data["id"]

        # List
        response = self.client.get("/api/v1/projects/projects/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

        # Retrieve
        response = self.client.get(f"/api/v1/projects/projects/{project_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Mars Habitat Plan")

        # Update
        response = self.client.patch(f"/api/v1/projects/projects/{project_id}/", {
            "status": "Active",
            "spent": "1200.00"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Active")
        self.assertEqual(response.data["spent"], "1200.00")

        # Delete
        response = self.client.delete(f"/api/v1/projects/projects/{project_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_project_assignment(self):
        """Verify project assignment endpoints."""
        # Create Project first
        project = Project.objects.create(
            code="PRJ-VENUS-002",
            name="Venus Cloud Detailing",
            client="ESA",
            start_date=datetime.date(2026, 7, 1),
            end_date=datetime.date(2027, 6, 30),
            status="Active"
        )
        
        # Create assignment
        payload = {
            "project_id": str(project.id),
            "employee_id": str(self.draftsman.id),
            "role": "Lead Detailing Engineer",
            "allocation_percentage": 50
        }
        response = self.client.post("/api/v1/projects/assignments/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        assignment_id = response.data["id"]

        # Retrieve details
        response = self.client.get(f"/api/v1/projects/assignments/{assignment_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["role"], "Lead Detailing Engineer")
        self.assertEqual(response.data["allocation_percentage"], 50)

        # Delete assignment
        response = self.client.delete(f"/api/v1/projects/assignments/{assignment_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

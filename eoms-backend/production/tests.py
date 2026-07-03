from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from production.models import ProductionEntry
from projects.models import Project
from masters.models import DrawingCategory
import datetime

User = get_user_model()

class ProductionEntryTests(APITestCase):
    """Test suite for the Production Entry features."""

    def setUp(self):
        # Create users
        self.draftsman = User.objects.create_user(
            email="draftsman@eoms.local",
            password="DraftsmanPass@123",
            first_name="Drafts",
            last_name="Man",
        )
        self.manager = User.objects.create_user(
            email="manager@eoms.local",
            password="ManagerPass@123",
            first_name="Manage",
            last_name="R",
        )

        # Seed roles for testing
        from rbac.models import Role, UserRole
        self.draftsman_role = Role.objects.create(name="Draftsman", code="DRAFTSMAN")
        self.manager_role = Role.objects.create(name="Operations Manager", code="OPS_MGR")
        
        UserRole.objects.create(user=self.draftsman, role=self.draftsman_role, is_active=True)
        UserRole.objects.create(user=self.manager, role=self.manager_role, is_active=True)

        # Create Master lookups
        self.project = Project.objects.create(
            code="PRJ-ORION-001",
            name="Orion Space Center",
            client="Orion Aerospace",
            start_date=datetime.date(2026, 1, 1),
            end_date=datetime.date(2026, 12, 31),
            status="Active"
        )
        self.drawing_category = DrawingCategory.objects.create(
            code="DRW-STRU-01",
            name="Structural Layout"
        )

        # Get JWT tokens
        self.draftsman_token = str(RefreshToken.for_user(self.draftsman).access_token)
        self.manager_token = str(RefreshToken.for_user(self.manager).access_token)


    def set_auth_header(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_unauthenticated_access_denied(self):
        """Verify that anonymous requests receive a 401 response."""
        response = self.client.get("/api/v1/production/entries/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_submit_production_log_success(self):
        """Draftsman can submit a production log entry successfully."""
        self.set_auth_header(self.draftsman_token)
        payload = {
            "project_id": str(self.project.id),
            "drawing_category_id": str(self.drawing_category.id),
            "date": "2026-06-30",
            "quantity": 5,
            "tonnage": 12.5,
            "remarks": "Completed section A plans"
        }
        response = self.client.post("/api/v1/production/entries/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "Submitted")
        self.assertEqual(response.data["employee_name"], "Drafts Man")
        self.assertEqual(response.data["project_code"], "PRJ-ORION-001")

        # Verify entry exists in DB
        entry = ProductionEntry.objects.get(id=response.data["id"])
        self.assertEqual(entry.employee, self.draftsman)
        self.assertEqual(entry.status, "Submitted")

    def test_validation_invalid_quantity_tonnage(self):
        """Verify that negative quantities or tonnages are rejected."""
        self.set_auth_header(self.draftsman_token)
        payload = {
            "project_id": str(self.project.id),
            "drawing_category_id": str(self.drawing_category.id),
            "date": "2026-06-30",
            "quantity": -2, # Invalid negative quantity
            "tonnage": 0.0, # Invalid zero tonnage
        }
        response = self.client.post("/api/v1/production/entries/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("quantity", response.data["error"]["details"])
        self.assertIn("tonnage", response.data["error"]["details"])

    def test_approve_entry_success(self):
        """Verify authorized user can approve a submitted production log."""
        entry = ProductionEntry.objects.create(
            employee=self.draftsman,
            project=self.project,
            drawing_category=self.drawing_category,
            date=datetime.date(2026, 6, 30),
            quantity=3,
            tonnage=7.2,
            status="Submitted"
        )
        self.set_auth_header(self.manager_token)
        response = self.client.patch(f"/api/v1/production/entries/{entry.id}/approve/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        entry.refresh_from_db()
        self.assertEqual(entry.status, "Approved")
        self.assertEqual(entry.approved_by, self.manager)

    def test_reject_entry_success(self):
        """Verify authorized user can reject a log and provide a reason."""
        entry = ProductionEntry.objects.create(
            employee=self.draftsman,
            project=self.project,
            drawing_category=self.drawing_category,
            date=datetime.date(2026, 6, 30),
            quantity=3,
            tonnage=7.2,
            status="Submitted"
        )
        self.set_auth_header(self.manager_token)
        payload = {"rejection_reason": "Drawings missing key measurements."}
        response = self.client.patch(f"/api/v1/production/entries/{entry.id}/reject/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        entry.refresh_from_db()
        self.assertEqual(entry.status, "Rejected")
        self.assertEqual(entry.rejection_reason, "Drawings missing key measurements.")
        self.assertEqual(entry.approved_by, self.manager)

    def test_reject_entry_missing_reason(self):
        """Verify that rejecting a log fails if no rejection reason is provided."""
        entry = ProductionEntry.objects.create(
            employee=self.draftsman,
            project=self.project,
            drawing_category=self.drawing_category,
            date=datetime.date(2026, 6, 30),
            quantity=3,
            tonnage=7.2,
            status="Submitted"
        )
        self.set_auth_header(self.manager_token)
        response = self.client.patch(f"/api/v1/production/entries/{entry.id}/reject/", {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("rejection_reason", response.data)

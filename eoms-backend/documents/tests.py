from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from projects.models import Project
from documents.models import Document, DocumentVersion, DocumentApproval, Revision, RevisionCharge
import datetime

User = get_user_model()

class DocumentAPITests(APITestCase):
    """Test suite for Document revision control and approvals APIs."""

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
        self.manager_role = Role.objects.create(name="Operations Manager", code="OPS_MGR")
        UserRole.objects.create(user=self.draftsman, role=self.manager_role, is_active=True)
        UserRole.objects.create(user=self.manager, role=self.manager_role, is_active=True)

        self.project = Project.objects.create(
            code="PRJ-ORION-001",
            name="Orion Space Center",
            client="Orion Aerospace",
            start_date=datetime.date(2026, 1, 1),
            end_date=datetime.date(2026, 12, 31),
            status="Active"
        )
        self.token = str(RefreshToken.for_user(self.draftsman).access_token)
        self.manager_token = str(RefreshToken.for_user(self.manager).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")


    def test_document_lifecycle(self):
        """Verify uploading document, versions, and approving."""
        # Mock file
        fake_file = SimpleUploadedFile("drawing_a.pdf", b"pdf content", content_type="application/pdf")

        # Create Document
        payload = {
            "document_number": "DOC-STR-001",
            "title": "Main Structural Frame",
            "remarks": "General arrangement drawing",
            "project_id": str(self.project.id),
            "department": "Engineering",
            "document_type": "Drawing",
            "file": fake_file
        }
        response = self.client.post("/api/v1/documents/documents/", payload, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        doc_id = response.data["id"]

        # Verify default Version 1 got created
        self.assertEqual(response.data["version"], 1)
        doc = Document.objects.get(id=doc_id)
        self.assertEqual(doc.versions.count(), 1)

        # Upload new Version
        new_fake_file = SimpleUploadedFile("drawing_a_v2.pdf", b"pdf content updated", content_type="application/pdf")
        version_payload = {
            "file": new_fake_file,
            "revision_code": "Rev-01",
            "change_summary": "Updated beam thickness."
        }
        response = self.client.post(f"/api/v1/documents/documents/{doc_id}/upload_version/", version_payload, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["version"], 2)

        # Create approval request
        approval = DocumentApproval.objects.create(
            document=doc,
            reviewer=self.manager,
            approval_status="Pending"
        )

        # Approve Document as manager
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.manager_token}")
        response = self.client.post(f"/api/v1/documents/approvals/{approval.id}/approve/", {"comments": "Good structural calculations."})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["approval_status"], "Approved")

        # Verify Document status is updated
        doc.refresh_from_db()
        self.assertEqual(doc.status, "Approved")

    def test_revisions_and_charges(self):
        """Verify revisions creation and payment charges management."""
        # Setup document and version
        fake_file = SimpleUploadedFile("spec.pdf", b"pdf data", content_type="application/pdf")
        doc = Document.objects.create(
            document_number="DOC-SPC-002",
            title="General Specs",
            project=self.project,
            uploaded_by=self.draftsman,
            department="Engineering",
            document_type="Specification",
            file=fake_file
        )
        version = DocumentVersion.objects.create(
            document=doc,
            version_number=1,
            revision_code="Rev-00",
            file=fake_file,
            uploaded_by=self.draftsman,
            is_current=True
        )

        # Create Revision request
        payload = {
            "document": str(doc.id),
            "document_version": str(version.id),
            "revision_number": 1,
            "description": "Design updates from client.",
            "status": "Pending"
        }
        response = self.client.post("/api/v1/documents/revisions/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        rev_id = response.data["id"]

        # Create Revision Charge
        charge = RevisionCharge.objects.create(
            revision_id=rev_id,
            charge_amount="1500.00",
            charge_reason="Client change request processing"
        )

        # Approve Revision
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.manager_token}")
        response = self.client.post(f"/api/v1/documents/revisions/{rev_id}/approve/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Approved")

        # Pay Charge
        response = self.client.post(f"/api/v1/documents/charges/{charge.id}/pay/", {"invoice_reference": "INV-1002"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["payment_status"], "Paid")

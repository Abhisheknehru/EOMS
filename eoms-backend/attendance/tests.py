from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from attendance.models import AttendanceRecord, LeaveRequest
import datetime

User = get_user_model()

class AttendanceAPITests(APITestCase):
    """Test suite for Attendance Records and Leave Request workflows."""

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
        self.token = str(RefreshToken.for_user(self.draftsman).access_token)
        self.manager_token = str(RefreshToken.for_user(self.manager).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")

    def test_attendance_record_crud(self):
        """Verify clock in/out CRUD features."""
        # Create record
        payload = {
            "employee_id": str(self.draftsman.id),
            "date": "2026-06-30",
            "status": "Present",
            "check_in": "09:00:00",
            "check_out": "17:00:00",
            "working_hours": 8.0,
            "overtime_hours": 0.0,
            "is_late": False
        }
        response = self.client.post("/api/v1/attendance/records/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        record_id = response.data["id"]

        # List records
        response = self.client.get("/api/v1/attendance/records/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

        # Retrieve
        response = self.client.get(f"/api/v1/attendance/records/{record_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Present")

        # Update
        response = self.client.patch(f"/api/v1/attendance/records/{record_id}/", {
            "overtime_hours": 1.5
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(float(response.data["overtime_hours"]), 1.5)

        # Delete
        response = self.client.delete(f"/api/v1/attendance/records/{record_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_leave_request_approval_workflow(self):
        """Verify leave request lifecycle: create, approve, reject."""
        # Create Leave Request
        payload = {
            "employee_id": str(self.draftsman.id),
            "leave_type": "Sick",
            "start_date": "2026-07-01",
            "end_date": "2026-07-03",
            "days_count": 3,
            "reason": "Doctor advised bed rest.",
            "status": "Pending"
        }
        response = self.client.post("/api/v1/attendance/leaves/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        leave_id = response.data["id"]

        # Approve leave as manager
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.manager_token}")
        response = self.client.post(f"/api/v1/attendance/leaves/{leave_id}/approve/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Approved")
        self.assertEqual(str(response.data["approved_by"]), str(self.manager.id))

        # Reset back to Pending for Rejection test
        leave = LeaveRequest.objects.get(id=leave_id)
        leave.status = "Pending"
        leave.approved_by = None
        leave.save()

        # Reject leave as manager
        response = self.client.post(f"/api/v1/attendance/leaves/{leave_id}/reject/", {
            "rejection_reason": "Team is short-handed during these dates."
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Rejected")
        self.assertEqual(response.data["rejection_reason"], "Team is short-handed during these dates.")

    def test_bulk_save_attendance(self):
        """Verify bulk save attendance API endpoint."""
        payload = {
            "date": "2026-06-30",
            "records": [
                {
                    "employee_id": str(self.draftsman.id),
                    "status": "Half-Day",  # should map to "Half Day"
                    "overtime_hours": 2.5,
                    "remarks": "Worked half day on-site."
                }
            ]
        }
        response = self.client.post("/api/v1/attendance/records/bulk_save/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify the record was created and mapped correctly
        record = AttendanceRecord.objects.get(employee=self.draftsman, date="2026-06-30")
        self.assertEqual(record.status, "Half Day")
        self.assertEqual(record.overtime_hours, 2.5)
        self.assertEqual(record.remarks, "Worked half day on-site.")

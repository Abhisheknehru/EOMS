from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from payroll.models import SalaryStructure, Payslip

User = get_user_model()

class PayrollAPITests(APITestCase):
    """Test suite for Payroll Salary Structures and Payslips management endpoints."""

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

    def test_salary_structure_crud(self):
        """Verify SalaryStructure CRUD features."""
        # Create
        payload = {
            "employee_id": str(self.draftsman.id),
            "basic_salary": "50000.00",
            "hra": "20000.00",
            "special_allowance": "10000.00",
            "conveyance_allowance": "5000.00",
            "pf_deduction": "6000.00",
            "esi_deduction": "1500.00",
            "tds_tax_deduction": "4000.00",
            "overtime_hourly_rate": "250.00"
        }
        response = self.client.post("/api/v1/payroll/structures/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        structure_id = response.data["id"]

        # Retrieve
        response = self.client.get(f"/api/v1/payroll/structures/{structure_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["basic_salary"], "50000.00")

        # Update
        response = self.client.patch(f"/api/v1/payroll/structures/{structure_id}/", {
            "basic_salary": "55000.00"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["basic_salary"], "55000.00")

        # Delete
        response = self.client.delete(f"/api/v1/payroll/structures/{structure_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_payslip_crud(self):
        """Verify Payslip CRUD features."""
        # Create
        payload = {
            "employee_id": str(self.draftsman.id),
            "period": "June 2026",
            "gross_earnings": "85000.00",
            "gross_deductions": "11500.00",
            "net_salary": "73500.00",
            "overtime_pay": "500.00",
            "bonus": "2000.00",
            "status": "Processing"
        }
        response = self.client.post("/api/v1/payroll/payslips/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        payslip_id = response.data["id"]

        # List
        response = self.client.get("/api/v1/payroll/payslips/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

        # Retrieve
        response = self.client.get(f"/api/v1/payroll/payslips/{payslip_id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Update
        response = self.client.patch(f"/api/v1/payroll/payslips/{payslip_id}/", {
            "status": "Paid",
            "paid_date": "2026-06-30"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Paid")

        # Delete
        response = self.client.delete(f"/api/v1/payroll/payslips/{payslip_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

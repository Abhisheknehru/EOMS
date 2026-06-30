from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from audit.models import AuditLog
from audit.services import AuditService
from rbac.models import Role, UserRole

User = get_user_model()

class AuditLogTests(APITestCase):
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
        self.employee_token = str(RefreshToken.for_user(self.employee).access_token)

    def test_audit_service_log(self):
        # Directly call AuditService.log
        log_entry = AuditService.log(
            action="Create",
            module="TestModule",
            entity_id="123",
            new_value={"data": "test"},
            user=self.admin
        )
        self.assertEqual(log_entry.action, "Create")
        self.assertEqual(log_entry.module, "TestModule")
        self.assertEqual(log_entry.user, self.admin)

    def test_get_audit_logs_as_admin(self):
        # Seed a log
        AuditService.log(action="Update", module="Projects", entity_id="proj-1", user=self.employee)

        url = reverse("audit:audit-log-list")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.admin_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data["count"], 1)

    def test_get_audit_logs_denied_for_employee(self):
        url = reverse("audit:audit-log-list")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.employee_token}")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

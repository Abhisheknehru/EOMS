from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from settings.models import SystemSetting
from audit.models import AuditLog
from rbac.models import Role, UserRole

User = get_user_model()

class SystemSettingTests(APITestCase):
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

    def test_create_and_update_setting_with_audit(self):
        url = reverse("settings:system-settings-list")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.admin_token}")
        
        # 1. Create a system setting
        post_data = {
            "key": "productivity_multiplier",
            "value": {"multiplier": 1.25}
        }
        response = self.client.post(url, post_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(SystemSetting.objects.get(key="productivity_multiplier").value["multiplier"], 1.25)
        
        # Check audit trail
        self.assertTrue(AuditLog.objects.filter(module="Settings", action="Create", entity_id="productivity_multiplier").exists())

        # 2. Update the system setting
        detail_url = reverse("settings:system-settings-detail", kwargs={"key": "productivity_multiplier"})
        patch_data = {
            "value": {"multiplier": 1.50}
        }
        response = self.client.patch(detail_url, patch_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check audit trail
        self.assertTrue(AuditLog.objects.filter(module="Settings", action="Update", entity_id="productivity_multiplier").exists())

    def test_settings_denied_for_employee(self):
        url = reverse("settings:system-settings-list")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.employee_token}")
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

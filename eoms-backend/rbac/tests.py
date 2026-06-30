from django.contrib.auth import get_user_model
from django.test import TestCase
from rbac.models import Role, Permission, UserRole, RolePermission

User = get_user_model()

class RBACModelTests(TestCase):
    """Test suite for RBAC (Role-Based Access Control) models and permissions."""

    def setUp(self):
        # Create standard user and superuser
        self.user = User.objects.create_user(
            email="employee@eoms.local",
            password="EmployeePass@123",
            first_name="Emp",
            last_name="Loyee",
        )
        self.superuser = User.objects.create_superuser(
            email="admin@eoms.local",
            password="AdminPass@123",
            first_name="Ad",
            last_name="Min",
        )

        # Create Role and Permission
        self.role = Role.objects.create(
            code="DRAFTSMAN",
            name="Draftsman",
            description="Draftsman role"
        )
        self.permission = Permission.objects.create(
            codename="projects.view_project",
            name="View Project",
            module="projects"
        )

    def test_create_role_and_permissions(self):
        """Verify role permissions can be linked and resolved."""
        # Link permission to role
        RolePermission.objects.create(
            role=self.role,
            permission=self.permission
        )
        self.assertEqual(self.role.permissions.count(), 1)
        self.assertEqual(self.role.permissions.first(), self.permission)

    def test_user_has_permission_codename(self):
        """Verify checking a user's RBAC permission status works properly."""
        # Link permission to role
        RolePermission.objects.create(
            role=self.role,
            permission=self.permission
        )

        # Initially user does not have permission
        self.assertFalse(self.user.has_permission_codename("projects.view_project"))

        # Assign role to user
        UserRole.objects.create(
            user=self.user,
            role=self.role,
            is_active=True
        )

        # User should now have permission
        self.assertTrue(self.user.has_permission_codename("projects.view_project"))

        # Deactivating the UserRole should revoke the permission
        ur = UserRole.objects.get(user=self.user, role=self.role)
        ur.is_active = False
        ur.save()
        self.assertFalse(self.user.has_permission_codename("projects.view_project"))

    def test_superuser_has_all_permissions(self):
        """Verify superusers automatically pass all permission checks."""
        self.assertTrue(self.superuser.has_permission_codename("any.fake.permission"))

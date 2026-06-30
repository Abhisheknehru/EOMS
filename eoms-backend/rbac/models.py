"""
RBAC Models — Role-Based Access Control

Schema:
  Role ─── RolePermission ─── Permission
   │
  UserRole ─── User
"""
import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models import TimeStampedModel


class Permission(TimeStampedModel):
    """
    A granular permission that can be assigned to roles.

    Codename convention: "<module>.<action>_<resource>"
    Examples: "employees.view_employee", "projects.create_project"
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    codename = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text=_("Format: <module>.<action>_<resource>  e.g. employees.view_employee"),
    )
    name = models.CharField(max_length=255, help_text=_("Human-readable permission name."))
    description = models.TextField(blank=True, default="")
    module = models.CharField(
        max_length=50,
        db_index=True,
        help_text=_("The application module this permission belongs to."),
    )

    class Meta:
        db_table = "rbac_permission"
        verbose_name = _("permission")
        verbose_name_plural = _("permissions")
        ordering = ["module", "codename"]
        indexes = [
            models.Index(fields=["module", "codename"], name="rbac_perm_module_code_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.module} | {self.name}"


class Role(TimeStampedModel):
    """
    A named collection of permissions.
    System roles (is_system_role=True) cannot be deleted via the API.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=20, unique=True, null=True, blank=True, db_index=True)
    name = models.CharField(max_length=100, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    is_system_role = models.BooleanField(
        default=False,
        help_text=_("System roles are protected and cannot be deleted."),
    )
    permissions = models.ManyToManyField(
        Permission,
        through="RolePermission",
        related_name="roles",
        blank=True,
    )

    class Meta:
        db_table = "rbac_role"
        verbose_name = _("role")
        verbose_name_plural = _("roles")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class RolePermission(TimeStampedModel):
    """Through table for Role ↔ Permission many-to-many."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="granted_role_permissions",
    )

    class Meta:
        db_table = "rbac_role_permission"
        verbose_name = _("role permission")
        verbose_name_plural = _("role permissions")
        unique_together = [("role", "permission")]

    def __str__(self) -> str:
        return f"{self.role.name} → {self.permission.codename}"


class UserRole(TimeStampedModel):
    """
    Assignment of a Role to a User.

    Includes audit trail (assigned_by, assigned_at) and
    optional time-bounding (valid_from, valid_until).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    is_active = models.BooleanField(default=True, db_index=True)
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_roles",
    )
    valid_from = models.DateTimeField(null=True, blank=True)
    valid_until = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "rbac_user_role"
        verbose_name = _("user role")
        verbose_name_plural = _("user roles")
        unique_together = [("user", "role")]
        indexes = [
            models.Index(fields=["user", "is_active"], name="rbac_userrole_user_active_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.user.email} → {self.role.name}"

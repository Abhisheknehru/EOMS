"""
Custom User model for EOMS.

Uses email as the authentication identifier.
Roles are managed via the RBAC app — no role field on this model.
"""
import uuid

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.models import TimeStampedModel
from users.managers import UserManager


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """
    Custom User model.

    Authentication: email + password.
    Roles: managed via rbac.UserRole (RBAC approach).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # ── Identity ──────────────────────────────────────────────────────────────
    email = models.EmailField(
        _("email address"),
        unique=True,
        db_index=True,
        error_messages={"unique": "A user with that email already exists."},
    )
    first_name = models.CharField(_("first name"), max_length=150, blank=True)
    last_name = models.CharField(_("last name"), max_length=150, blank=True)

    # ── Status Flags ─────────────────────────────────────────────────────────
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_("Designates whether this user account is active."),
    )
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the user can log into the admin site."),
    )

    # ── Profile ───────────────────────────────────────────────────────────────
    phone_number = models.CharField(max_length=20, blank=True, default="")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    date_joined = models.DateTimeField(_("date joined"), default=timezone.now)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    # ── Employee Link (placeholder — FK added in Sprint 1 employees module) ──
    # employee = models.OneToOneField(
    #     "employees.Employee",
    #     null=True,
    #     blank=True,
    #     on_delete=models.SET_NULL,
    #     related_name="user",
    # )

    # ── Manager ───────────────────────────────────────────────────────────────
    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        db_table = "users_user"
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ["email"]
        indexes = [
            models.Index(fields=["email"], name="users_user_email_idx"),
            models.Index(fields=["is_active"], name="users_user_is_active_idx"),
        ]

    def __str__(self) -> str:
        return self.email

    def get_full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip() or self.email

    def get_short_name(self) -> str:
        return self.first_name or self.email.split("@")[0]

    @property
    def full_name(self) -> str:
        return self.get_full_name()

    def get_roles(self):
        """Return all active roles assigned to this user."""
        return self.user_roles.select_related("role").filter(  # type: ignore[attr-defined]
            is_active=True
        )

    def has_role(self, role_name: str) -> bool:
        """Check if the user has a specific named role."""
        return self.user_roles.filter(  # type: ignore[attr-defined]
            role__name=role_name, is_active=True
        ).exists()

    def has_permission_codename(self, codename: str) -> bool:
        """Check RBAC permission by codename."""
        if self.is_superuser:
            return True
        return self.user_roles.filter(  # type: ignore[attr-defined]
            is_active=True,
            role__role_permissions__permission__codename=codename,
        ).exists()

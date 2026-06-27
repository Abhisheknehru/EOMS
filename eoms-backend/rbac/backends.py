"""
RBAC authentication backend.

Integrates with Django's permission system so that
`user.has_perm("module.codename")` checks RBAC UserRole→Role→Permission.
"""
from django.contrib.auth.backends import ModelBackend


class RBACBackend(ModelBackend):
    """
    Custom authentication backend that resolves permissions through
    the RBAC role hierarchy.
    """

    def has_perm(self, user_obj, perm: str, obj=None) -> bool:
        """
        Check if the user has a permission via their RBAC roles.

        Superusers bypass all checks.
        Inactive users are always denied.
        """
        if not user_obj or not user_obj.is_active:
            return False
        if user_obj.is_superuser:
            return True

        return (
            user_obj.user_roles.filter(
                is_active=True,
                role__role_permissions__permission__codename=perm,
            ).exists()
        )

    def get_all_permissions(self, user_obj, obj=None) -> set:
        """Return all permission codenames for this user via RBAC."""
        if not user_obj or not user_obj.is_active:
            return set()
        if user_obj.is_superuser:
            from rbac.models import Permission

            return set(Permission.objects.values_list("codename", flat=True))

        return set(
            user_obj.user_roles.filter(is_active=True)
            .values_list(
                "role__role_permissions__permission__codename", flat=True
            )
            .distinct()
        )

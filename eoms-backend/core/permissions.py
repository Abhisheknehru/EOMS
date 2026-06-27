"""
Core permission classes and mixins for DRF views.
"""
from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """
    Object-level permission: only allows owners of an object to access it.
    Assumes the model instance has a `user` or `owner` attribute.
    """

    message = "You do not have permission to access this resource."

    def has_object_permission(self, request, view, obj):
        owner = getattr(obj, "user", None) or getattr(obj, "owner", None)
        return owner == request.user


class IsActiveUser(BasePermission):
    """Deny access to inactive user accounts."""

    message = "Your account is inactive. Please contact an administrator."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
        )


class HasRBACPermission(BasePermission):
    """
    RBAC-based permission check.

    Views using this permission must define a `required_permission` attribute
    in the format "<module>.<action>" (e.g., "employees.view_employee").
    """

    message = "You do not have the required permission."

    def has_permission(self, request, view):
        required = getattr(view, "required_permission", None)
        if not required:
            return True  # No restriction defined
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.has_perm(required)


class ReadOnly(BasePermission):
    """Allow GET, HEAD, OPTIONS — deny all write operations."""

    def has_permission(self, request, view):
        return request.method in ("GET", "HEAD", "OPTIONS")

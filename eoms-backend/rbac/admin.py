"""RBAC admin configuration."""
from django.contrib import admin

from rbac.models import Permission, Role, RolePermission, UserRole


class RolePermissionInline(admin.TabularInline):
    model = RolePermission
    extra = 1
    autocomplete_fields = ["permission"]


class UserRoleInline(admin.TabularInline):
    model = UserRole
    extra = 1
    autocomplete_fields = ["user", "role"]


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ["codename", "name", "module", "created_at"]
    list_filter = ["module"]
    search_fields = ["codename", "name", "module"]
    ordering = ["module", "codename"]


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["name", "is_system_role", "created_at"]
    list_filter = ["is_system_role"]
    search_fields = ["name", "description"]
    inlines = [RolePermissionInline]

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of system roles."""
        if obj and obj.is_system_role:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "is_active", "assigned_by", "created_at"]
    list_filter = ["is_active", "role"]
    search_fields = ["user__email", "role__name"]
    autocomplete_fields = ["user", "role", "assigned_by"]
    raw_id_fields = []

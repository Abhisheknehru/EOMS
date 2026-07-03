from rest_framework import serializers

from masters.models import Department, DrawingCategory, Section, Team
from rbac.models import Role


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "code", "name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_code(self, value):
        return value.upper()


class SectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Section
        fields = ["id", "code", "name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_code(self, value):
        return value.upper()


class DrawingCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DrawingCategory
        fields = ["id", "code", "name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_code(self, value):
        return value.upper()


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "code", "name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_code(self, value):
        return value.upper()


class TeamSerializer(serializers.ModelSerializer):
    section_name = serializers.CharField(source="section.name", read_only=True)
    manager_name = serializers.CharField(source="manager.get_full_name", read_only=True)

    class Meta:
        model = Team
        fields = ["id", "name", "section", "section_name", "manager", "manager_name", "description", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]

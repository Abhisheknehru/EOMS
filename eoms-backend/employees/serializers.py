"""
Employee serializers — flat read response + create/update inputs.
"""
from django.contrib.auth import get_user_model
from rest_framework import serializers

from employees.models import Employee
from masters.models import Department, Section, Team
from rbac.models import Role

User = get_user_model()


class EmployeeSerializer(serializers.ModelSerializer):
    """Flat read response merging User fields with Employee profile fields."""

    id = serializers.UUIDField(source="user.id", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    phone_number = serializers.CharField(source="user.phone_number", read_only=True, allow_null=True)
    avatar = serializers.ImageField(source="user.avatar", read_only=True, allow_null=True)
    is_active = serializers.BooleanField(source="user.is_active", read_only=True)
    date_joined = serializers.DateTimeField(source="user.date_joined", read_only=True)
    last_login = serializers.DateTimeField(source="user.last_login", read_only=True, allow_null=True)
    roles = serializers.SerializerMethodField()
    department = serializers.SerializerMethodField()
    section = serializers.SerializerMethodField()
    team = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone_number",
            "avatar",
            "is_active",
            "date_joined",
            "last_login",
            "roles",
            "employee_code",
            "department",
            "section",
            "team",
        ]

    def get_roles(self, obj):
        return [
            {"id": str(ur.role.id), "name": ur.role.name}
            for ur in obj.user.user_roles.filter(is_active=True).select_related("role")
        ]

    def get_department(self, obj):
        return obj.department.name if obj.department else None

    def get_section(self, obj):
        return obj.section.name if obj.section else None

    def get_team(self, obj):
        return obj.team.name if obj.team else None


class EmployeeCreateSerializer(serializers.Serializer):
    """Input serializer for creating a new employee."""

    employee_code = serializers.CharField(max_length=20)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    department = serializers.CharField(required=False, allow_blank=True)
    section = serializers.CharField(required=False, allow_blank=True)
    team = serializers.CharField(required=False, allow_blank=True)
    role = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value.lower()

    def validate_employee_code(self, value):
        if Employee.objects.filter(employee_code=value).exists():
            raise serializers.ValidationError(f"Employee code '{value}' already exists.")
        return value.upper()


class EmployeeUpdateSerializer(serializers.Serializer):
    """Input serializer for updating an existing employee."""

    employee_code = serializers.CharField(max_length=20, required=False)
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=False)
    phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    department = serializers.CharField(required=False, allow_blank=True)
    section = serializers.CharField(required=False, allow_blank=True)
    team = serializers.CharField(required=False, allow_blank=True)
    role = serializers.CharField(required=False, allow_blank=True)

"""
Employee views — list, create, retrieve, update, and toggle active status.
"""
import logging

from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from core.pagination import StandardResultsPagination
from employees.models import Employee
from employees.serializers import (
    EmployeeCreateSerializer,
    EmployeeSerializer,
    EmployeeUpdateSerializer,
)
from masters.models import Department, Section, Team
from rbac.models import Role, UserRole

User = get_user_model()
logger = logging.getLogger("eoms")


class EmployeeListCreateView(APIView):
    """
    GET  /api/v1/employees/ — paginated list of all employees
    POST /api/v1/employees/ — create a new employee (user + profile + role)
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        queryset = (
            Employee.objects.select_related("user", "department", "section", "team")
            .prefetch_related("user__user_roles__role")
            .all()
        )

        user = request.user
        
        admin_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "HR", "Admin"]
        manager_roles = ["Project Manager", "Section Manager", "Assistant Section Manager", "Manager"]

        if user.is_superuser or any(user.has_role(r) for r in admin_roles):
            pass # Can see all employees
        elif any(user.has_role(r) for r in manager_roles):
            # Can only see employees in the same department
            if hasattr(user, "employee_profile") and user.employee_profile.department:
                queryset = queryset.filter(department=user.employee_profile.department)
            else:
                queryset = queryset.none()
        else:
            # Default (e.g. Draftsman): can only see themselves
            queryset = queryset.filter(user=user)

        # Optional filters
        dept = request.query_params.get("department")
        role_name = request.query_params.get("role")
        is_active = request.query_params.get("is_active")
        search = request.query_params.get("search")

        if dept:
            queryset = queryset.filter(department__name=dept)
        if role_name:
            queryset = queryset.filter(user__user_roles__role__name=role_name, user__user_roles__is_active=True)
        if is_active is not None:
            queryset = queryset.filter(user__is_active=is_active.lower() == "true")
        if search:
            queryset = queryset.filter(
                employee_code__icontains=search
            ) | queryset.filter(
                user__first_name__icontains=search
            ) | queryset.filter(
                user__last_name__icontains=search
            ) | queryset.filter(
                user__email__icontains=search
            )

        paginator = StandardResultsPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = EmployeeSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @transaction.atomic
    def post(self, request: Request) -> Response:
        serializer = EmployeeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        department = Department.objects.filter(name=data.get("department", "")).first()
        section = Section.objects.filter(name=data.get("section", "")).first()
        team = Team.objects.filter(name=data.get("team", "")).first()
        role = Role.objects.filter(name=data.get("role", "")).first()

        user = User.objects.create_user(
            email=data["email"],
            password="EOMSUser@1234!",
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone_number=data.get("phone_number", ""),
        )

        employee = Employee.objects.create(
            user=user,
            employee_code=data["employee_code"],
            department=department,
            section=section,
            team=team,
        )

        if role:
            UserRole.objects.create(user=user, role=role, assigned_by=request.user)

        # Trigger Notifications
        try:
            from notifications.utils import create_notification, notify_all_admins
            notify_all_admins(
                title="👤 New Employee Added",
                message=f"{user.get_full_name()} joined the {department.name if department else 'General'} Department.",
                notification_type="employee_added",
                module="employees",
                reference_id=str(user.id)
            )
            create_notification(
                user=user,
                title="👋 Welcome to EOMS",
                message=f"Welcome to EOMS, {user.first_name}! Your profile has been set up successfully.",
                notification_type="welcome",
                module="employees",
                reference_id=str(user.id)
            )
        except Exception as e:
            logger.error(f"Failed to create notification on employee create: {e}")

        logger.info("Employee created", extra={"employee_code": employee.employee_code, "by": str(request.user.id)})
        employee.refresh_from_db()
        return Response(EmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)


class EmployeeDetailView(APIView):
    """
    GET   /api/v1/employees/{user_id}/ — retrieve a single employee
    PATCH /api/v1/employees/{user_id}/ — update employee fields
    """

    permission_classes = [IsAuthenticated]

    def _get_employee(self, user_id):
        return get_object_or_404(
            Employee.objects.select_related("user", "department", "section", "team")
            .prefetch_related("user__user_roles__role"),
            user_id=user_id,
        )

    def get(self, request: Request, user_id) -> Response:
        employee = self._get_employee(user_id)
        return Response(EmployeeSerializer(employee).data)

    @transaction.atomic
    def patch(self, request: Request, user_id) -> Response:
        employee = self._get_employee(user_id)
        serializer = EmployeeUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = employee.user

        if "first_name" in data:
            user.first_name = data["first_name"]
        if "last_name" in data:
            user.last_name = data["last_name"]
        if "email" in data:
            if User.objects.exclude(pk=user.pk).filter(email__iexact=data["email"]).exists():
                return Response(
                    {"error": {"code": "duplicate_email", "message": "A user with this email already exists."}},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            user.email = data["email"].lower()
        if "phone_number" in data:
            user.phone_number = data["phone_number"]
        user.save()

        if "employee_code" in data:
            new_code = data["employee_code"].upper()
            if Employee.objects.exclude(pk=employee.pk).filter(employee_code=new_code).exists():
                return Response(
                    {"error": {"code": "duplicate_code", "message": f"Employee code '{new_code}' already exists."}},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            employee.employee_code = new_code

        if "department" in data:
            employee.department = Department.objects.filter(name=data["department"]).first()
        if "section" in data:
            employee.section = Section.objects.filter(name=data["section"]).first()
        if "team" in data:
            employee.team = Team.objects.filter(name=data["team"]).first()
        employee.save()

        if "role" in data and data["role"]:
            role = Role.objects.filter(name=data["role"]).first()
            if role:
                UserRole.objects.filter(user=user).update(is_active=False)
                UserRole.objects.update_or_create(
                    user=user, role=role,
                    defaults={"is_active": True, "assigned_by": request.user},
                )

        # Trigger Notification
        try:
            from notifications.utils import create_notification
            create_notification(
                user=user,
                title="👤 Employee Updated",
                message="Your employee profile has been updated by administration.",
                notification_type="employee_updated",
                module="employees",
                reference_id=str(user.id)
            )
        except Exception as e:
            logger.error(f"Failed to create notification on employee update: {e}")

        employee.refresh_from_db()
        return Response(EmployeeSerializer(employee).data)


class EmployeeToggleStatusView(APIView):
    """POST /api/v1/employees/{user_id}/toggle-status/ — flip is_active on the user account."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request, user_id) -> Response:
        employee = get_object_or_404(
            Employee.objects.select_related("user", "department", "section", "team")
            .prefetch_related("user__user_roles__role"),
            user_id=user_id,
        )
        user = employee.user
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])

        # Trigger Notification
        try:
            from notifications.utils import create_notification
            status_text = "activated" if user.is_active else "deactivated"
            create_notification(
                user=user,
                title=f"👤 Account {status_text.capitalize()}",
                message=f"Your user account has been {status_text} by the system administrator.",
                notification_type="employee_status_toggled",
                module="employees",
                reference_id=str(user.id)
            )
        except Exception as e:
            logger.error(f"Failed to create notification on employee toggle: {e}")

        logger.info("Employee status toggled", extra={"user_id": str(user.id), "is_active": user.is_active})
        return Response(EmployeeSerializer(employee).data)

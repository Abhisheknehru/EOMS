"""
Masters views — CRUD for Departments, Sections, Drawing Categories, and Roles.
"""
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from masters.models import Department, DrawingCategory, Section, Team
from masters.serializers import (
    DepartmentSerializer,
    DrawingCategorySerializer,
    RoleSerializer,
    SectionSerializer,
    TeamSerializer,
)

from rbac.models import Role


# ── Departments ───────────────────────────────────────────────────────────────

class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["code", "name"]
    ordering_fields = ["name", "code", "created_at"]


class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete"]


# ── Sections ──────────────────────────────────────────────────────────────────

class SectionListCreateView(generics.ListCreateAPIView):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["code", "name"]
    ordering_fields = ["name", "code", "created_at"]


class SectionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete"]


# ── Teams ─────────────────────────────────────────────────────────────────────

class TeamListCreateView(generics.ListCreateAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "section__name"]
    ordering_fields = ["name", "created_at"]


class TeamDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete"]


# ── Drawing Categories ────────────────────────────────────────────────────────

class DrawingCategoryListCreateView(generics.ListCreateAPIView):
    queryset = DrawingCategory.objects.all()
    serializer_class = DrawingCategorySerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["code", "name"]
    ordering_fields = ["name", "code", "created_at"]


class DrawingCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = DrawingCategory.objects.all()
    serializer_class = DrawingCategorySerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete"]


# ── Roles (RBAC) ──────────────────────────────────────────────────────────────

class RoleListCreateView(generics.ListCreateAPIView):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["code", "name"]
    ordering_fields = ["name", "code", "created_at"]


class RoleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "delete"]

    def destroy(self, request, *args, **kwargs):
        role = self.get_object()
        if role.is_system_role:
            return Response(
                {"error": {"code": "system_role", "message": "System roles cannot be deleted."}},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().destroy(request, *args, **kwargs)

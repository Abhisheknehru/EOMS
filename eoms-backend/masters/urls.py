from django.urls import path

from masters.views import (
    DepartmentDetailView,
    DepartmentListCreateView,
    DrawingCategoryDetailView,
    DrawingCategoryListCreateView,
    RoleDetailView,
    RoleListCreateView,
    SectionDetailView,
    SectionListCreateView,
    TeamDetailView,
    TeamListCreateView,
)

app_name = "masters"

urlpatterns = [
    path("departments/", DepartmentListCreateView.as_view(), name="department-list"),
    path("departments/<uuid:pk>/", DepartmentDetailView.as_view(), name="department-detail"),
    path("sections/", SectionListCreateView.as_view(), name="section-list"),
    path("sections/<uuid:pk>/", SectionDetailView.as_view(), name="section-detail"),
    path("drawing-categories/", DrawingCategoryListCreateView.as_view(), name="drawing-category-list"),
    path("drawing-categories/<uuid:pk>/", DrawingCategoryDetailView.as_view(), name="drawing-category-detail"),
    path("roles/", RoleListCreateView.as_view(), name="role-list"),
    path("roles/<uuid:pk>/", RoleDetailView.as_view(), name="role-detail"),
    path("teams/", TeamListCreateView.as_view(), name="team-list"),
    path("teams/<uuid:pk>/", TeamDetailView.as_view(), name="team-detail"),
]

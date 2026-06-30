from django.urls import path, include
from rest_framework.routers import DefaultRouter
from documents.views import (
    DocumentViewSet,
    DocumentVersionViewSet,
    DocumentApprovalViewSet,
    RevisionViewSet,
    RevisionChargeViewSet
)

app_name = "documents"

router = DefaultRouter()
router.register("documents", DocumentViewSet, basename="document")
router.register("versions", DocumentVersionViewSet, basename="version")
router.register("approvals", DocumentApprovalViewSet, basename="approval")
router.register("revisions", RevisionViewSet, basename="revision")
router.register("charges", RevisionChargeViewSet, basename="charge")

urlpatterns = [
    path("", include(router.urls)),
]

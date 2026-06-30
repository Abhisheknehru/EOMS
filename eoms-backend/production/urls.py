from django.urls import path, include
from rest_framework.routers import DefaultRouter
from production.views import ProductionEntryViewSet

app_name = "production"

router = DefaultRouter()
router.register("entries", ProductionEntryViewSet, basename="production-entry")

urlpatterns = [
    path("", include(router.urls)),
]

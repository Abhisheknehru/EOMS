from rest_framework.routers import DefaultRouter
from settings.views import SystemSettingViewSet

app_name = "settings"

router = DefaultRouter()
router.register(r"config", SystemSettingViewSet, basename="system-settings")

urlpatterns = router.urls

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from attendance.views import AttendanceRecordViewSet, LeaveRequestViewSet

app_name = "attendance"

router = DefaultRouter()
router.register("records", AttendanceRecordViewSet, basename="record")
router.register("leaves", LeaveRequestViewSet, basename="leave")

urlpatterns = [
    path("", include(router.urls)),
]

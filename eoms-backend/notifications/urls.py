from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NotificationViewSet

router = DefaultRouter()
router.register(r'', NotificationViewSet, basename='notification')

app_name = 'notifications'

urlpatterns = [
    # Direct explicit overrides to match requested API designs perfectly
    path('read/<uuid:pk>/', NotificationViewSet.as_view({'patch': 'read'}), name='notification-read-direct'),
    path('read-all/', NotificationViewSet.as_view({'patch': 'read_all'}), name='notification-read-all-direct'),
    path('', include(router.urls)),
]

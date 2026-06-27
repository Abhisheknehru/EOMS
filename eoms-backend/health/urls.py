"""Health check URL patterns."""
from django.urls import path

from health import views

urlpatterns = [
    path("", views.AliveView.as_view(), name="health-alive"),
    path("db/", views.DatabaseHealthView.as_view(), name="health-db"),
    path("redis/", views.RedisHealthView.as_view(), name="health-redis"),
    path("celery/", views.CeleryHealthView.as_view(), name="health-celery"),
    path("storage/", views.StorageHealthView.as_view(), name="health-storage"),
    path("all/", views.AllHealthView.as_view(), name="health-all"),
]

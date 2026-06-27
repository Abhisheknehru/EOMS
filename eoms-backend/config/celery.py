"""
Celery application configuration for EOMS.
"""
import os

from celery import Celery
from celery.signals import setup_logging

# Set the default Django settings module for Celery
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("eoms")

# Use Django settings for Celery configuration
# Namespace 'CELERY' means all celery-related config keys start with CELERY_
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discover tasks from all installed apps
app.autodiscover_tasks()

# ── Queue Definitions ─────────────────────────────────────────────────────────
app.conf.task_queues = {
    "default": {"exchange": "default", "routing_key": "default"},
    "high_priority": {"exchange": "high_priority", "routing_key": "high_priority"},
    "low_priority": {"exchange": "low_priority", "routing_key": "low_priority"},
}
app.conf.task_default_queue = "default"
app.conf.task_default_exchange = "default"
app.conf.task_default_routing_key = "default"


@setup_logging.connect
def config_loggers(*args, **kwargs):
    """Configure Celery logging to use Django logging settings."""
    from logging.config import dictConfig
    from django.conf import settings

    dictConfig(settings.LOGGING)


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Debug task to verify Celery is working."""
    print(f"Request: {self.request!r}")

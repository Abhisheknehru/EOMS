"""
EOMS Django project package.

Exposes Celery application so 'celery -A config' works.
"""
from .celery import app as celery_app  # noqa: F401

__all__ = ["celery_app"]

"""
EOMS Django project package.

Exposes Celery application so 'celery -A config' works.
The import is guarded so that `manage.py` works locally even
when dependencies are not yet fully installed.
"""
try:
    from .celery import app as celery_app  # noqa: F401

    __all__ = ["celery_app"]
except ImportError:
    # Celery not installed — safe to ignore outside the worker context.
    pass

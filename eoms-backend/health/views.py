"""
Health check views for EOMS.

Endpoints:
  GET /api/health/           — alive (no dependencies)
  GET /api/health/db/        — PostgreSQL connectivity
  GET /api/health/redis/     — Redis connectivity
  GET /api/health/celery/    — Celery worker reachability
  GET /api/health/storage/   — Default storage backend
  GET /api/health/all/       — All checks combined
"""
import logging
import time

from django.conf import settings
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger("eoms")

_HEALTH_SCHEMA = {"type": "object", "properties": {
    "status": {"type": "string", "example": "ok"},
    "check": {"type": "string"},
    "latency_ms": {"type": "number"},
}}


def _time_check(fn) -> tuple[bool, float, str]:
    """
    Run a health check function and measure its latency.
    Returns (ok: bool, latency_ms: float, error_message: str).
    """
    start = time.monotonic()
    try:
        fn()
        latency = round((time.monotonic() - start) * 1000, 2)
        return True, latency, ""
    except Exception as exc:
        latency = round((time.monotonic() - start) * 1000, 2)
        return False, latency, str(exc)


class AliveView(APIView):
    """
    GET /api/health/
    Minimal liveness probe. Returns 200 immediately — no DB/Redis calls.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request: Request) -> Response:
        return Response(
            {
                "status": "ok",
                "service": "eoms-backend",
                "version": getattr(settings, "APP_VERSION", "unknown"),
            }
        )


class DatabaseHealthView(APIView):
    """GET /api/health/db/ — Check PostgreSQL connectivity."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request: Request) -> Response:
        def check():
            from django.db import connection

            connection.ensure_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

        ok, latency, error = _time_check(check)
        payload = {
            "status": "ok" if ok else "error",
            "check": "database",
            "latency_ms": latency,
        }
        if not ok:
            payload["error"] = error
            logger.error("Health check failed: database", extra={"error": error})
        return Response(payload, status=status.HTTP_200_OK if ok else status.HTTP_503_SERVICE_UNAVAILABLE)


class RedisHealthView(APIView):
    """GET /api/health/redis/ — Check Redis connectivity."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request: Request) -> Response:
        def check():
            import redis

            r = redis.from_url(settings.REDIS_URL)
            r.ping()

        ok, latency, error = _time_check(check)
        payload = {
            "status": "ok" if ok else "error",
            "check": "redis",
            "latency_ms": latency,
        }
        if not ok:
            payload["error"] = error
            logger.error("Health check failed: redis", extra={"error": error})
        return Response(payload, status=status.HTTP_200_OK if ok else status.HTTP_503_SERVICE_UNAVAILABLE)


class CeleryHealthView(APIView):
    """GET /api/health/celery/ — Check Celery worker reachability."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request: Request) -> Response:
        def check():
            from config.celery import app as celery_app

            inspect = celery_app.control.inspect(timeout=3)
            active = inspect.ping()
            if not active:
                raise RuntimeError("No Celery workers responded to ping.")

        ok, latency, error = _time_check(check)
        payload = {
            "status": "ok" if ok else "error",
            "check": "celery",
            "latency_ms": latency,
        }
        if not ok:
            payload["error"] = error
            logger.warning("Health check: celery workers unreachable", extra={"error": error})
        return Response(payload, status=status.HTTP_200_OK if ok else status.HTTP_503_SERVICE_UNAVAILABLE)


class StorageHealthView(APIView):
    """GET /api/health/storage/ — Check default storage backend."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request: Request) -> Response:
        def check():
            from django.core.files.base import ContentFile
            from django.core.files.storage import default_storage

            test_path = "_health_check_test.txt"
            default_storage.save(test_path, ContentFile(b"eoms-health-check"))
            default_storage.delete(test_path)

        ok, latency, error = _time_check(check)
        payload = {
            "status": "ok" if ok else "error",
            "check": "storage",
            "latency_ms": latency,
        }
        if not ok:
            payload["error"] = error
            logger.error("Health check failed: storage", extra={"error": error})
        return Response(payload, status=status.HTTP_200_OK if ok else status.HTTP_503_SERVICE_UNAVAILABLE)


class AllHealthView(APIView):
    """
    GET /api/health/all/
    Runs all health checks and returns a combined report.
    Overall status is 'ok' only if all checks pass.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request: Request) -> Response:
        checks = {
            "database": _db_check,
            "redis": _redis_check,
            "storage": _storage_check,
        }

        results = {}
        all_ok = True

        for name, fn in checks.items():
            ok, latency, error = _time_check(fn)
            results[name] = {
                "status": "ok" if ok else "error",
                "latency_ms": latency,
            }
            if not ok:
                results[name]["error"] = error
                all_ok = False

        http_status = status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(
            {
                "status": "ok" if all_ok else "degraded",
                "checks": results,
                "version": getattr(settings, "APP_VERSION", "unknown"),
            },
            status=http_status,
        )


# ── Standalone check functions (reusable) ────────────────────────────────────

def _db_check():
    from django.db import connection
    connection.ensure_connection()
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")


def _redis_check():
    import redis
    r = redis.from_url(settings.REDIS_URL)
    r.ping()


def _storage_check():
    from django.core.files.base import ContentFile
    from django.core.files.storage import default_storage
    test_path = "_health_check_test.txt"
    default_storage.save(test_path, ContentFile(b"eoms-health-check"))
    default_storage.delete(test_path)

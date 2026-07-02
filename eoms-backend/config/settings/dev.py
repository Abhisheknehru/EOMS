"""
EOMS — Development Settings
Extends base settings with development-specific configuration.
"""
from .base import *  # noqa: F401, F403

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "backend", "0.0.0.0"]  # noqa: S104

# ── Development-only Apps ─────────────────────────────────────────────────────
INSTALLED_APPS += [  # noqa: F405
    "django_extensions",
]

# ── Database — show queries in dev ────────────────────────────────────────────
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    DATABASES["default"]["OPTIONS"]["options"] = "-c search_path=public"  # noqa: F405

# ── Email — use console backend for quick debugging ───────────────────────────
# EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ── Django Debug Toolbar (optional — install separately) ──────────────────────
# INSTALLED_APPS += ["debug_toolbar"]
# MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
# INTERNAL_IPS = ["127.0.0.1"]

# ── Logging — more verbose in dev ─────────────────────────────────────────────
LOGGING["loggers"]["django.db.backends"]["level"] = "DEBUG"  # noqa: F405
LOGGING["loggers"]["eoms"]["level"] = "DEBUG"  # noqa: F405

# ── Spectacular — allow schema endpoint without auth ─────────────────────────
SPECTACULAR_SETTINGS["SERVE_AUTHENTICATION_CLASSES"] = []  # noqa: F405
SPECTACULAR_SETTINGS["SERVE_PERMISSIONS"] = [  # noqa: F405
    "rest_framework.permissions.AllowAny"
]

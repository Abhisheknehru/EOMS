"""
Custom DRF exception handler for consistent error responses.

All API errors will follow the format:
{
    "error": {
        "code": "error_code",
        "message": "Human-readable message",
        "details": { ... }  // optional
    },
    "status": 400
}
"""
import logging

from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("eoms")


def custom_exception_handler(exc, context):
    """
    Custom exception handler that wraps DRF exceptions in a consistent
    JSON envelope.
    """
    # Let DRF handle the initial processing
    response = exception_handler(exc, context)

    if response is not None:
        # DRF handled it — reshape the response
        error_code = _get_error_code(exc)
        message = _get_message(exc, response)
        details = _get_details(exc, response)

        response.data = {
            "error": {
                "code": error_code,
                "message": message,
                "details": details,
            },
            "status": response.status_code,
        }

        logger.warning(
            "API error",
            extra={
                "error_code": error_code,
                "status": response.status_code,
                "view": context.get("view").__class__.__name__
                if context.get("view")
                else None,
                "method": context.get("request").method
                if context.get("request")
                else None,
                "details": details,
            },
        )
    else:
        # Unhandled exception — return 500
        logger.exception("Unhandled exception", exc_info=exc)
        
        from django.conf import settings
        error_msg = "An unexpected error occurred."
        if settings.DEBUG:
            error_msg = f"{exc.__class__.__name__}: {str(exc)}"
            
        response = Response(
            {
                "error": {
                    "code": "internal_server_error",
                    "message": error_msg,
                    "details": {},
                },
                "status": 500,
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response


def _get_error_code(exc) -> str:
    """Map exception to a machine-readable error code."""
    from rest_framework.exceptions import (
        AuthenticationFailed,
        MethodNotAllowed,
        NotAuthenticated,
        NotFound,
        ParseError,
        PermissionDenied,
        Throttled,
        ValidationError,
    )

    mapping = {
        NotAuthenticated: "not_authenticated",
        AuthenticationFailed: "authentication_failed",
        PermissionDenied: "permission_denied",
        NotFound: "not_found",
        MethodNotAllowed: "method_not_allowed",
        ValidationError: "validation_error",
        ParseError: "parse_error",
        Throttled: "throttled",
    }

    for exc_class, code in mapping.items():
        if isinstance(exc, exc_class):
            return code

    return getattr(exc, "default_code", "error")


def _get_message(exc, response) -> str:
    """Extract a clean human-readable message."""
    if hasattr(exc, "detail"):
        detail = exc.detail
        if isinstance(detail, str):
            return detail
        if isinstance(detail, list) and detail:
            first = detail[0]
            return str(first) if not isinstance(first, dict) else "Validation error."
        if isinstance(detail, dict):
            for value in detail.values():
                if isinstance(value, list) and value:
                    return str(value[0])
    return str(exc)


def _get_details(exc, response) -> dict:
    """Extract detailed validation errors."""
    if hasattr(exc, "detail") and isinstance(exc.detail, dict):
        return {
            field: [str(e) for e in errors] if isinstance(errors, list) else [str(errors)]
            for field, errors in exc.detail.items()
        }
    return {}

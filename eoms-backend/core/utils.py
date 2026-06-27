"""
Core utility functions used across the EOMS project.
"""
import hashlib
import logging
import uuid
from typing import Any

logger = logging.getLogger("eoms")


def generate_uuid() -> str:
    """Generate a new UUID4 string."""
    return str(uuid.uuid4())


def hash_string(value: str, algorithm: str = "sha256") -> str:
    """Hash a string using the specified algorithm."""
    h = hashlib.new(algorithm)
    h.update(value.encode("utf-8"))
    return h.hexdigest()


def build_success_response(data: Any = None, message: str = "Success") -> dict:
    """Build a standardised success response body."""
    response: dict = {"message": message}
    if data is not None:
        response["data"] = data
    return response


def get_client_ip(request) -> str:
    """Extract the client's real IP address from the request."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")

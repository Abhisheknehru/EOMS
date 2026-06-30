import threading
from core.utils import get_client_ip

_thread_locals = threading.local()

def get_current_user():
    return getattr(_thread_locals, "user", None)

def get_current_ip():
    return getattr(_thread_locals, "ip", None)

class AuditMiddleware:
    """
    Middleware that captures the current authenticated user and IP address
    for auditing database mutations and tracking session interactions.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _thread_locals.user = request.user if request.user and request.user.is_authenticated else None
        _thread_locals.ip = get_client_ip(request)
        
        try:
            response = self.get_response(request)
        finally:
            # Clean up after request is finished
            if hasattr(_thread_locals, "user"):
                del _thread_locals.user
            if hasattr(_thread_locals, "ip"):
                del _thread_locals.ip
                
        return response

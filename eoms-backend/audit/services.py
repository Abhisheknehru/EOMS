from audit.models import AuditLog
from audit.middleware import get_current_user, get_current_ip

class AuditService:
    @staticmethod
    def log(action, module, entity_id=None, previous_value=None, new_value=None, user=None, ip_address=None):
        """
        Centrally records business events and CRUD changes into AuditLog.
        """
        # Fall back to middleware captured context
        user = user or get_current_user()
        ip_address = ip_address or get_current_ip()

        return AuditLog.objects.create(
            user=user,
            action=action,
            module=module,
            entity_id=str(entity_id) if entity_id else None,
            previous_value=previous_value,
            new_value=new_value,
            ip_address=ip_address,
        )

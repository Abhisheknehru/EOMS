from django.contrib.auth import get_user_model
from django.db import models
from .models import Notification

User = get_user_model()

def create_notification(user, title, message, notification_type, module, priority="MEDIUM", reference_id=None):
    """
    Utility function to create a persistent notification for a user.
    """
    if user is None:
        return None
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        type=notification_type,
        module=module,
        priority=priority,
        reference_id=reference_id
    )

def notify_all_admins(title, message, notification_type, module, priority="MEDIUM", reference_id=None):
    """
    Notify all System Admins, Managing Directors, Operations Managers, Technical Managers, and HR.
    """
    # Fetch all admins and superusers
    admins = User.objects.filter(
        models.Q(is_superuser=True) | 
        models.Q(user_roles__role__name__in=["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "HR", "Admin"])
    ).distinct()
    
    notifications = []
    for admin in admins:
        notifications.append(
            create_notification(admin, title, message, notification_type, module, priority, reference_id)
        )
    return notifications

def notify_user_by_role(role_name, title, message, notification_type, module, priority="MEDIUM", reference_id=None):
    """
    Notify all users having a specific role.
    """
    users = User.objects.filter(user_roles__role__name=role_name, user_roles__is_active=True).distinct()
    for u in users:
        create_notification(u, title, message, notification_type, module, priority, reference_id)

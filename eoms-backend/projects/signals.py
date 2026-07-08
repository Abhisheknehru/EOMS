"""
Project signals — trigger WhatsApp notification when an employee is assigned to a project.
"""
import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)


@receiver(post_save, sender="projects.ProjectAssignment")
def on_project_assignment_created(sender, instance, created, **kwargs):
    if not created:
        return  # Only notify on new assignments, not updates

    from notifications.tasks import send_whatsapp_assignment_notification

    try:
        send_whatsapp_assignment_notification.delay(str(instance.id))
        logger.info("Queued WhatsApp notification for assignment %s", instance.id)
    except Exception as exc:
        logger.error("Failed to queue WhatsApp task for assignment %s: %s", instance.id, exc)

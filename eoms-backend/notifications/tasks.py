"""
Celery tasks for async WhatsApp notifications.
"""
import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_whatsapp_assignment_notification(self, assignment_id: str):
    """
    Send a WhatsApp notification to the assigned employee via Green API.
    Only requires a phone number on the employee's profile — no per-user API key.
    Retries up to 3 times with 60s delay on failure.
    """
    from projects.models import ProjectAssignment
    from notifications.whatsapp import send_whatsapp, build_assignment_message

    try:
        assignment = (
            ProjectAssignment.objects
            .select_related("project", "employee", "employee__employee_profile")
            .get(id=assignment_id)
        )
    except ProjectAssignment.DoesNotExist:
        logger.warning("Assignment %s not found — skipping WhatsApp", assignment_id)
        return

    user = assignment.employee
    phone = getattr(user, "phone_number", "") or ""

    if not phone:
        logger.info("Skipping WhatsApp for %s — no phone number on record", user.email)
        return

    project = assignment.project
    message = build_assignment_message(
        employee_name=user.first_name or user.email,
        project_code=project.code,
        project_name=project.name,
        role=assignment.role,
        start_date=project.start_date.strftime("%d %b %Y"),
        end_date=project.end_date.strftime("%d %b %Y"),
        allocation=assignment.allocation_percentage,
    )

    success = send_whatsapp(phone=phone, message=message)
    if not success:
        raise self.retry(exc=Exception("WhatsApp send failed"))

"""User signals."""
import logging

from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

logger = logging.getLogger("users")

User = get_user_model()


@receiver(post_save, sender=User)
def user_post_save(sender, instance: "User", created: bool, **kwargs) -> None:
    """Log user creation events."""
    if created:
        logger.info(
            "New user created",
            extra={"user_id": str(instance.id), "email": instance.email},
        )

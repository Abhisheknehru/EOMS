"""
Core abstract base models.

All application models should inherit from these to ensure
consistent metadata fields across the entire schema.
"""
import uuid

from django.db import models


class TimeStampedModel(models.Model):
    """
    Abstract base class providing created_at and updated_at timestamps.
    """

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class UUIDModel(models.Model):
    """
    Abstract base class providing a UUID primary key.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """
    Abstract base class providing soft-delete functionality.
    Records are marked as deleted rather than physically removed.
    """

    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        "users.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="%(app_label)s_%(class)s_deletions",
    )

    class Meta:
        abstract = True

    def soft_delete(self, user=None):
        """Mark the record as deleted."""
        from django.utils import timezone

        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.deleted_by = user
        self.save(update_fields=["is_deleted", "deleted_at", "deleted_by"])

    def restore(self):
        """Restore a soft-deleted record."""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None
        self.save(update_fields=["is_deleted", "deleted_at", "deleted_by"])


class BaseModel(UUIDModel, TimeStampedModel, SoftDeleteModel):
    """
    Full-featured abstract base model combining UUID PK, timestamps,
    and soft-delete. Use this as the base for all business models.
    """

    class Meta:
        abstract = True
        ordering = ["-created_at"]

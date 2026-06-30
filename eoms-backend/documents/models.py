from django.db import models
from django.conf import settings
from core.models import BaseModel

class Document(BaseModel):
    DOCUMENT_TYPE_CHOICES = (
        ("Drawing", "Drawing"),
        ("Calculation", "Calculation"),
        ("Report", "Report"),
        ("Specification", "Specification"),
        ("BOQ", "BOQ"),
        ("Other", "Other"),
    )

    STATUS_CHOICES = (
        ("Draft", "Draft"),
        ("Under Review", "Under Review"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
        ("Archived", "Archived"),
    )

    document_number = models.CharField(max_length=100, unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    project = models.ForeignKey("projects.Project", on_delete=models.CASCADE, related_name="documents")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="uploaded_documents")
    department = models.CharField(max_length=100)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPE_CHOICES)
    file = models.FileField(upload_to="documents/")
    current_version = models.IntegerField(default=1)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Draft")
    upload_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "documents_document"
        ordering = ["-upload_date"]

    def __str__(self):
        return f"{self.document_number} - {self.title}"

class DocumentVersion(BaseModel):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="versions")
    version_number = models.IntegerField()
    revision_code = models.CharField(max_length=50)
    file = models.FileField(upload_to="document_versions/")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="uploaded_versions")
    change_summary = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    is_current = models.BooleanField(default=False)

    class Meta:
        db_table = "documents_version"
        ordering = ["-version_number"]
        unique_together = ("document", "version_number")

    def __str__(self):
        return f"{self.document.document_number} - v{self.version_number} ({self.revision_code})"

class DocumentApproval(BaseModel):
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )

    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="approvals")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="document_reviews")
    approval_status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Pending")
    comments = models.TextField(blank=True, default="")
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "documents_approval"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Approval request - {self.document.document_number} - Reviewer: {self.reviewer.email}"

class Revision(BaseModel):
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )

    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="document_revisions")
    document_version = models.ForeignKey(DocumentVersion, on_delete=models.CASCADE, related_name="version_revisions")
    revision_number = models.IntegerField()
    revision_reason = models.TextField()
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="requested_revisions")
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_revisions")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Pending")
    effective_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "documents_revision"
        ordering = ["-revision_number"]

    def __str__(self):
        return f"Revision {self.revision_number} - {self.document.document_number}"

class RevisionCharge(BaseModel):
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Paid", "Paid"),
        ("Waived", "Waived"),
    )

    revision = models.OneToOneField(Revision, on_delete=models.CASCADE, related_name="charge")
    charge_amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="INR")
    charge_reason = models.TextField()
    payment_status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Pending")
    invoice_reference = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = "documents_revisioncharge"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Charge {self.charge_amount} {self.currency} for Revision {self.revision.revision_number}"

from django.contrib import admin
from documents.models import Document, DocumentVersion, DocumentApproval, Revision, RevisionCharge

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("document_number", "title", "project", "uploaded_by", "document_type", "current_version", "status", "upload_date")
    list_filter = ("status", "document_type", "project", "department")
    search_fields = ("document_number", "title", "description")

@admin.register(DocumentVersion)
class DocumentVersionAdmin(admin.ModelAdmin):
    list_display = ("document", "version_number", "revision_code", "uploaded_by", "created_at", "is_current")
    list_filter = ("is_current",)
    search_fields = ("document__document_number", "revision_code", "change_summary")

@admin.register(DocumentApproval)
class DocumentApprovalAdmin(admin.ModelAdmin):
    list_display = ("document", "reviewer", "approval_status", "reviewed_at")
    list_filter = ("approval_status",)
    search_fields = ("document__document_number", "reviewer__email")

@admin.register(Revision)
class RevisionAdmin(admin.ModelAdmin):
    list_display = ("document", "revision_number", "requested_by", "status", "effective_date")
    list_filter = ("status",)
    search_fields = ("document__document_number", "revision_reason")

@admin.register(RevisionCharge)
class RevisionChargeAdmin(admin.ModelAdmin):
    list_display = ("revision", "charge_amount", "currency", "payment_status", "invoice_reference")
    list_filter = ("payment_status", "currency")
    search_fields = ("revision__document__document_number", "invoice_reference")

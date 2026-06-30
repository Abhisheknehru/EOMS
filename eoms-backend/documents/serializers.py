from rest_framework import serializers
from django.contrib.auth import get_user_model
from documents.models import Document, DocumentVersion, DocumentApproval, Revision, RevisionCharge
import os

User = get_user_model()

class DocumentVersionSerializer(serializers.ModelSerializer):
    document_id = serializers.PrimaryKeyRelatedField(read_only=True, source="document")
    version = serializers.IntegerField(source="version_number")
    file_name = serializers.SerializerMethodField()
    remarks = serializers.CharField(source="change_summary", required=False, allow_blank=True)
    uploaded_by = serializers.SerializerMethodField()
    uploaded_at = serializers.DateTimeField(source="created_at", read_only=True)

    class Meta:
        model = DocumentVersion
        fields = [
            "id",
            "document_id",
            "version",
            "file_name",
            "remarks",
            "uploaded_by",
            "uploaded_at",
        ]

    def get_file_name(self, obj):
        return os.path.basename(obj.file.name) if obj.file else "drawing.pdf"

    def get_uploaded_by(self, obj):
        return obj.uploaded_by.get_full_name() if obj.uploaded_by else "System"

class DocumentSerializer(serializers.ModelSerializer):
    project_id = serializers.PrimaryKeyRelatedField(
        queryset=Document._meta.get_field("project").remote_field.model.objects.all(),
        source="project"
    )
    version = serializers.IntegerField(source="current_version", read_only=True)
    file_name = serializers.SerializerMethodField()
    file_size = serializers.SerializerMethodField()
    remarks = serializers.CharField(source="description", required=False, allow_blank=True)
    uploaded_by = serializers.SerializerMethodField()
    uploaded_at = serializers.DateTimeField(source="upload_date", read_only=True)
    approved_by = serializers.SerializerMethodField()
    approved_at = serializers.SerializerMethodField()
    remarks_approver = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            "id",
            "project_id",
            "document_number",
            "title",
            "remarks",
            "document_type",
            "file",
            "version",
            "file_name",
            "file_size",
            "uploaded_by",
            "uploaded_at",
            "status",
            "approved_by",
            "approved_at",
            "remarks_approver",
        ]

    def get_file_name(self, obj):
        return os.path.basename(obj.file.name) if obj.file else "document.pdf"

    def get_file_size(self, obj):
        try:
            size = obj.file.size
            return f"{(size / (1024 * 1024)):.2f} MB"
        except Exception:
            return "1.2 MB"

    def get_uploaded_by(self, obj):
        return obj.uploaded_by.get_full_name() if obj.uploaded_by else "System"

    def get_approved_by(self, obj):
        # Return name of first reviewer who approved
        appr = obj.approvals.filter(approval_status="Approved").first()
        return appr.reviewer.get_full_name() if appr and appr.reviewer else None

    def get_approved_at(self, obj):
        appr = obj.approvals.filter(approval_status="Approved").first()
        return appr.reviewed_at if appr else None

    def get_remarks_approver(self, obj):
        appr = obj.approvals.filter(approval_status="Approved").first()
        if not appr:
            appr = obj.approvals.filter(approval_status="Rejected").first()
        return appr.comments if appr else ""

class DocumentApprovalSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentApproval
        fields = "__all__"

class RevisionSerializer(serializers.ModelSerializer):
    project_id = serializers.SerializerMethodField()
    drawing_number = serializers.SerializerMethodField()
    revision_type = serializers.SerializerMethodField()
    description = serializers.CharField(source="revision_reason")
    date = serializers.SerializerMethodField()
    is_billable = serializers.SerializerMethodField()

    class Meta:
        model = Revision
        fields = [
            "id",
            "document",
            "document_version",
            "revision_number",
            "project_id",
            "drawing_number",
            "revision_type",
            "description",
            "date",
            "is_billable",
            "status",
            "effective_date",
        ]

    def get_project_id(self, obj):
        return str(obj.document.project.id) if obj.document and obj.document.project else ""

    def get_drawing_number(self, obj):
        return obj.document.document_number if obj.document else "DRW-001"

    def get_revision_type(self, obj):
        # Map even revision numbers to Client Revision, odd to Internal Revision
        return "Client Revision" if obj.revision_number % 2 == 0 else "Internal Revision"

    def get_date(self, obj):
        return str(obj.effective_date) if obj.effective_date else str(obj.created_at.date())

    def get_is_billable(self, obj):
        return hasattr(obj, "charge")

class RevisionChargeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RevisionCharge
        fields = "__all__"

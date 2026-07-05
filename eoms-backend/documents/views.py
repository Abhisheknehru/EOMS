from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.http import FileResponse
from django.utils import timezone
from django.db import transaction
from projects.models import Project
from documents.models import Document, DocumentVersion, DocumentApproval, Revision, RevisionCharge
from documents.serializers import (
    DocumentSerializer,
    DocumentVersionSerializer,
    DocumentApprovalSerializer,
    RevisionSerializer,
    RevisionChargeSerializer
)

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Document.objects.all()
        
        global_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Document Controller"]
        if user.is_superuser or any(user.has_role(role) for role in global_roles):
            return qs
            
        allowed_projects = Project.objects.filter(assignments__employee=user)
        return qs.filter(project__in=allowed_projects).distinct()

    @transaction.atomic
    def perform_create(self, serializer):
        # Set uploaded_by to current user
        doc = serializer.save(uploaded_by=self.request.user)
        # Create initial Version 1
        DocumentVersion.objects.create(
            document=doc,
            version_number=1,
            revision_code="Rev-00",
            file=doc.file,
            uploaded_by=self.request.user,
            change_summary="Initial drawing upload",
            is_current=True
        )
        
        # Trigger Notification
        try:
            from notifications.utils import notify_all_admins
            notify_all_admins(
                title="📄 New Drawing Uploaded",
                message=f"New drawing sheet '{doc.title}' uploaded by {self.request.user.get_full_name()}.",
                notification_type="drawing_uploaded",
                module="drawings",
                reference_id=str(doc.id)
            )
        except Exception:
            pass

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def upload_version(self, request, pk=None):
        doc = self.get_object()
        file = request.FILES.get("file")
        revision_code = request.data.get("revision_code", "Rev-01")
        change_summary = request.data.get("change_summary", "Updated drawing sheet")

        if not file:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        # De-activate previous current version
        DocumentVersion.objects.filter(document=doc, is_current=True).update(is_current=False)

        # Increment current version
        next_ver = doc.current_version + 1
        doc.current_version = next_ver
        doc.file = file
        doc.status = "Under Review"
        doc.save()

        # Create new version
        ver = DocumentVersion.objects.create(
            document=doc,
            version_number=next_ver,
            revision_code=revision_code,
            file=file,
            uploaded_by=request.user,
            change_summary=change_summary,
            is_current=True
        )

        serializer = DocumentSerializer(doc, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        doc = self.get_object()
        if not doc.file:
            return Response({"error": "File does not exist"}, status=status.HTTP_404_NOT_FOUND)
        return FileResponse(doc.file.open("rb"), as_attachment=True)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def approve(self, request, pk=None):
        doc = self.get_object()
        doc.status = "Approved"
        doc.save()
        
        # Optionally create a DocumentApproval record for audit trace
        DocumentApproval.objects.create(
            document=doc,
            reviewer=request.user,
            approval_status="Approved",
            comments=request.data.get("comments", "Approved"),
            reviewed_at=timezone.now()
        )

        # Trigger Notification
        try:
            from notifications.utils import create_notification, notify_all_admins
            title_text = "✅ Drawings Approved"
            msg_text = f"Drawing sheet '{doc.title}' has been approved by {request.user.get_full_name()}."
            create_notification(
                user=doc.uploaded_by,
                title=title_text,
                message=msg_text,
                notification_type="drawing_approved",
                module="drawings",
                reference_id=str(doc.id)
            )
            notify_all_admins(
                title=title_text,
                message=msg_text,
                notification_type="drawing_approved",
                module="drawings",
                reference_id=str(doc.id)
            )
        except Exception:
            pass
        
        serializer = self.get_serializer(doc)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def reject(self, request, pk=None):
        doc = self.get_object()
        doc.status = "Rejected"
        doc.save()
        
        DocumentApproval.objects.create(
            document=doc,
            reviewer=request.user,
            approval_status="Rejected",
            comments=request.data.get("comments", "Rejected"),
            reviewed_at=timezone.now()
        )

        # Trigger Notification
        try:
            from notifications.utils import create_notification
            create_notification(
                user=doc.uploaded_by,
                title="❌ Drawing Rejected",
                message=f"Drawing sheet '{doc.title}' has been rejected by {request.user.get_full_name()}.",
                notification_type="drawing_rejected",
                module="drawings",
                reference_id=str(doc.id)
            )
        except Exception:
            pass
        
        serializer = self.get_serializer(doc)
        return Response(serializer.data, status=status.HTTP_200_OK)

class DocumentVersionViewSet(viewsets.ModelViewSet):
    queryset = DocumentVersion.objects.all()
    serializer_class = DocumentVersionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = DocumentVersion.objects.all()
        
        global_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Document Controller"]
        if user.is_superuser or any(user.has_role(role) for role in global_roles):
            return qs
            
        allowed_projects = Project.objects.filter(assignments__employee=user)
        return qs.filter(document__project__in=allowed_projects).distinct()

class DocumentApprovalViewSet(viewsets.ModelViewSet):
    queryset = DocumentApproval.objects.all()
    serializer_class = DocumentApprovalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = DocumentApproval.objects.all()
        
        global_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Document Controller"]
        if user.is_superuser or any(user.has_role(role) for role in global_roles):
            return qs
            
        allowed_projects = Project.objects.filter(assignments__employee=user)
        return qs.filter(document__project__in=allowed_projects).distinct()

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def approve(self, request, pk=None):
        approval = self.get_object()
        approval.approval_status = "Approved"
        approval.comments = request.data.get("comments", "Approved during review desk")
        approval.reviewed_at = timezone.now()
        approval.save()

        # Check if all approvals for the document are approved
        doc = approval.document
        pending = DocumentApproval.objects.filter(document=doc, approval_status="Pending").exists()
        if not pending:
            doc.status = "Approved"
            doc.save()

        serializer = self.get_serializer(approval)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def reject(self, request, pk=None):
        approval = self.get_object()
        approval.approval_status = "Rejected"
        approval.comments = request.data.get("comments", "Rejected during review desk")
        approval.reviewed_at = timezone.now()
        approval.save()

        # Mark document as Rejected
        doc = approval.document
        doc.status = "Rejected"
        doc.save()

        serializer = self.get_serializer(approval)
        return Response(serializer.data, status=status.HTTP_200_OK)

class RevisionViewSet(viewsets.ModelViewSet):
    queryset = Revision.objects.all()
    serializer_class = RevisionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Revision.objects.all()
        
        global_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Document Controller"]
        if user.is_superuser or any(user.has_role(role) for role in global_roles):
            return qs
            
        allowed_projects = Project.objects.filter(assignments__employee=user)
        return qs.filter(document__project__in=allowed_projects).distinct()

    @transaction.atomic
    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def approve(self, request, pk=None):
        rev = self.get_object()
        rev.status = "Approved"
        rev.approved_by = request.user
        rev.effective_date = timezone.now().date()
        rev.save()

        # Trigger Notification
        try:
            from notifications.utils import create_notification
            create_notification(
                user=rev.requested_by,
                title="📄 Revision Approved",
                message=f"Revision request for '{rev.document.title}' has been approved.",
                notification_type="revision_approved",
                module="drawings",
                reference_id=str(rev.id)
            )
        except Exception:
            pass

        serializer = self.get_serializer(rev)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def reject(self, request, pk=None):
        rev = self.get_object()
        rev.status = "Rejected"
        rev.approved_by = request.user
        rev.save()
        serializer = self.get_serializer(rev)
        return Response(serializer.data, status=status.HTTP_200_OK)

class RevisionChargeViewSet(viewsets.ModelViewSet):
    queryset = RevisionCharge.objects.all()
    serializer_class = RevisionChargeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = RevisionCharge.objects.all()
        
        global_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Document Controller"]
        if user.is_superuser or any(user.has_role(role) for role in global_roles):
            return qs
            
        allowed_projects = Project.objects.filter(assignments__employee=user)
        return qs.filter(revision__document__project__in=allowed_projects).distinct()

    @action(detail=True, methods=["post"])
    def pay(self, request, pk=None):
        charge = self.get_object()
        charge.payment_status = "Paid"
        charge.invoice_reference = request.data.get("invoice_reference", "INV-PAID")
        charge.save()
        serializer = self.get_serializer(charge)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def waive(self, request, pk=None):
        charge = self.get_object()
        charge.payment_status = "Waived"
        charge.save()
        serializer = self.get_serializer(charge)
        return Response(serializer.data, status=status.HTTP_200_OK)

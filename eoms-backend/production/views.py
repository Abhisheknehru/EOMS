from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from production.models import ProductionEntry
from production.serializers import ProductionEntrySerializer
from audit.services import AuditService

class ProductionEntryViewSet(viewsets.ModelViewSet):
    queryset = ProductionEntry.objects.all()
    serializer_class = ProductionEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_param = self.request.query_params.get("status")
        employee_param = self.request.query_params.get("employee")
        project_param = self.request.query_params.get("project")

        if status_param:
            queryset = queryset.filter(status=status_param)
        if employee_param:
            queryset = queryset.filter(employee_id=employee_param)
        if project_param:
            queryset = queryset.filter(project_id=project_param)
            
        return queryset

    def perform_create(self, serializer):
        entry = serializer.save(employee=self.request.user)
        AuditService.log(
            action="Create",
            module="Production",
            entity_id=entry.id,
            new_value={"quantity": entry.quantity, "tonnage": entry.tonnage, "status": entry.status},
            user=self.request.user
        )

    def perform_update(self, serializer):
        old_entry = self.get_object()
        old_val = {"quantity": old_entry.quantity, "tonnage": old_entry.tonnage, "status": old_entry.status}
        entry = serializer.save()
        AuditService.log(
            action="Update",
            module="Production",
            entity_id=entry.id,
            previous_value=old_val,
            new_value={"quantity": entry.quantity, "tonnage": entry.tonnage, "status": entry.status},
            user=self.request.user
        )

    def perform_destroy(self, instance):
        entity_id = instance.id
        old_val = {"quantity": instance.quantity, "tonnage": instance.tonnage, "status": instance.status}
        instance.delete()
        AuditService.log(
            action="Delete",
            module="Production",
            entity_id=entity_id,
            previous_value=old_val,
            user=self.request.user
        )

    @action(detail=True, methods=["patch"])
    def approve(self, request, pk=None):
        entry = self.get_object()
        old_status = entry.status
        entry.status = "Approved"
        entry.approved_by = request.user
        entry.save()
        
        AuditService.log(
            action="Approval",
            module="Production",
            entity_id=entry.id,
            previous_value={"status": old_status},
            new_value={"status": "Approved"},
            user=request.user
        )
        
        serializer = self.get_serializer(entry)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["patch"])
    def reject(self, request, pk=None):
        entry = self.get_object()
        old_status = entry.status
        rejection_reason = request.data.get("rejection_reason", "")
        if not rejection_reason:
            return Response(
                {"rejection_reason": "This field is required for rejection."},
                status=status.HTTP_400_BAD_REQUEST
            )
        entry.status = "Rejected"
        entry.approved_by = request.user
        entry.rejection_reason = rejection_reason
        entry.save()
        
        AuditService.log(
            action="Rejection",
            module="Production",
            entity_id=entry.id,
            previous_value={"status": old_status},
            new_value={"status": "Rejected", "reason": rejection_reason},
            user=request.user
        )
        
        serializer = self.get_serializer(entry)
        return Response(serializer.data, status=status.HTTP_200_OK)

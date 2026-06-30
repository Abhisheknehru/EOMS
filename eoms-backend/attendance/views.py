from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from attendance.models import AttendanceRecord, LeaveRequest
from attendance.serializers import AttendanceRecordSerializer, LeaveRequestSerializer
from audit.services import AuditService

class AttendanceRecordViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.all()
    serializer_class = AttendanceRecordSerializer
    permission_classes = [IsAuthenticated]

class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        leave = serializer.save(employee=self.request.user)
        AuditService.log(
            action="Create",
            module="Leaves",
            entity_id=leave.id,
            new_value={"leave_type": leave.leave_type, "start_date": str(leave.start_date), "status": leave.status},
            user=self.request.user
        )

    def perform_update(self, serializer):
        old_leave = self.get_object()
        old_val = {"status": old_leave.status}
        leave = serializer.save()
        AuditService.log(
            action="Update",
            module="Leaves",
            entity_id=leave.id,
            previous_value=old_val,
            new_value={"status": leave.status},
            user=self.request.user
        )

    def perform_destroy(self, instance):
        entity_id = instance.id
        old_val = {"status": instance.status}
        instance.delete()
        AuditService.log(
            action="Delete",
            module="Leaves",
            entity_id=entity_id,
            previous_value=old_val,
            user=self.request.user
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        leave_request = self.get_object()
        old_status = leave_request.status
        leave_request.status = "Approved"
        leave_request.approved_by = request.user
        leave_request.save()
        
        AuditService.log(
            action="Approval",
            module="Leaves",
            entity_id=leave_request.id,
            previous_value={"status": old_status},
            new_value={"status": "Approved"},
            user=request.user
        )
        
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        leave_request = self.get_object()
        old_status = leave_request.status
        leave_request.status = "Rejected"
        rejection_reason = request.data.get("rejection_reason", "")
        leave_request.rejection_reason = rejection_reason
        leave_request.save()
        
        AuditService.log(
            action="Rejection",
            module="Leaves",
            entity_id=leave_request.id,
            previous_value={"status": old_status},
            new_value={"status": "Rejected", "reason": rejection_reason},
            user=request.user
        )
        
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data, status=status.HTTP_200_OK)

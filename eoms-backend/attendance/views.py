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
    filterset_fields = ["date", "employee"]

    @action(detail=False, methods=["post"])
    def bulk_save(self, request):
        date_str = request.data.get("date")
        records = request.data.get("records", [])
        if not date_str:
            return Response({"error": "Date is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        saved_records = []
        for item in records:
            employee_id = item.get("employee_id")
            # Map status correctly (e.g. Half-Day -> Half Day, On Duty -> Present)
            frontend_status = item.get("status", "Present")
            if frontend_status == "Half-Day":
                attendance_status = "Half Day"
            elif frontend_status == "On Duty":
                attendance_status = "Present"
            else:
                attendance_status = frontend_status
            
            overtime_hours = float(item.get("overtime_hours", 0.0) or 0.0)
            remarks = item.get("remarks", "")
            
            # Retrieve or create record
            record, created = AttendanceRecord.objects.update_or_create(
                employee_id=employee_id,
                date=date_str,
                defaults={
                    "status": attendance_status,
                    "overtime_hours": overtime_hours,
                    "remarks": remarks,
                }
            )
            saved_records.append(record.id)
            
            # Log audit trail using AuditService
            AuditService.log(
                action="Update" if not created else "Create",
                module="Attendance",
                entity_id=record.id,
                new_value={
                    "employee_id": str(employee_id),
                    "status": attendance_status,
                    "overtime_hours": overtime_hours,
                    "remarks": remarks,
                },
                user=request.user
            )
            
        # Trigger Notification
        try:
            from notifications.utils import notify_all_admins
            notify_all_admins(
                title="📅 Attendance Submitted",
                message=f"Today's attendance has been submitted by {request.user.get_full_name()}.",
                notification_type="attendance_submitted",
                module="attendance"
            )
        except Exception:
            pass

        return Response({"message": f"Successfully processed {len(saved_records)} records."}, status=status.HTTP_200_OK)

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

        # Trigger Notification
        try:
            from notifications.utils import notify_all_admins
            notify_all_admins(
                title="📅 Leave Requested",
                message=f"{self.request.user.get_full_name()} requested {leave.leave_type} leave.",
                notification_type="leave_requested",
                module="attendance",
                reference_id=str(leave.id)
            )
        except Exception:
            pass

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
        
        # Trigger Notification
        try:
            from notifications.utils import create_notification
            create_notification(
                user=leave_request.employee,
                title="📅 Leave Request Approved",
                message=f"Your leave request starting {leave_request.start_date} was approved.",
                notification_type="leave_approved",
                module="attendance",
                reference_id=str(leave_request.id)
            )
        except Exception:
            pass
        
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
        
        # Trigger Notification
        try:
            from notifications.utils import create_notification
            create_notification(
                user=leave_request.employee,
                title="📅 Leave Request Rejected",
                message=f"Your leave request starting {leave_request.start_date} was rejected. Reason: {rejection_reason}",
                notification_type="leave_rejected",
                module="attendance",
                reference_id=str(leave_request.id)
            )
        except Exception:
            pass

        serializer = self.get_serializer(leave_request)
        return Response(serializer.data, status=status.HTTP_200_OK)

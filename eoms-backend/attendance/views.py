from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from attendance.models import AttendanceRecord, LeaveRequest
from attendance.serializers import AttendanceRecordSerializer, LeaveRequestSerializer

class AttendanceRecordViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.all()
    serializer_class = AttendanceRecordSerializer
    permission_classes = [IsAuthenticated]

class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        leave_request = self.get_object()
        leave_request.status = "Approved"
        leave_request.approved_by = request.user
        leave_request.save()
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        leave_request = self.get_object()
        leave_request.status = "Rejected"
        rejection_reason = request.data.get("rejection_reason", "")
        leave_request.rejection_reason = rejection_reason
        leave_request.save()
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data, status=status.HTTP_200_OK)

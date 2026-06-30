from rest_framework import serializers
from django.contrib.auth import get_user_model
from attendance.models import AttendanceRecord, LeaveRequest

User = get_user_model()

class AttendanceRecordSerializer(serializers.ModelSerializer):
    employee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="employee"
    )

    class Meta:
        model = AttendanceRecord
        fields = [
            "id",
            "employee_id",
            "date",
            "status",
            "check_in",
            "check_out",
            "working_hours",
            "overtime_hours",
            "is_late",
            "is_early_exit",
            "remarks",
        ]

class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="employee"
    )
    applied_at = serializers.DateTimeField(source="created_at", read_only=True)
    approved_by = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), required=False, allow_null=True
    )

    class Meta:
        model = LeaveRequest
        fields = [
            "id",
            "employee_id",
            "leave_type",
            "start_date",
            "end_date",
            "days_count",
            "status",
            "reason",
            "applied_at",
            "approved_by",
            "rejection_reason",
        ]

from rest_framework import serializers
from audit.models import AuditLog

class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "user",
            "user_email",
            "user_name",
            "action",
            "module",
            "entity_id",
            "previous_value",
            "new_value",
            "timestamp",
            "ip_address",
        ]

    def get_user_name(self, obj):
        return obj.user.get_full_name() if obj.user else "System"

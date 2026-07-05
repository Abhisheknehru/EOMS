from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    userId = serializers.PrimaryKeyRelatedField(source='user', read_only=True)
    isRead = serializers.BooleanField(source='is_read', required=False)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)
    referenceId = serializers.CharField(source='reference_id', allow_null=True, required=False)

    class Meta:
        model = Notification
        fields = [
            'id',
            'title',
            'message',
            'type',
            'module',
            'priority',
            'referenceId',
            'userId',
            'isRead',
            'createdAt',
        ]
        read_only_fields = ['id', 'userId', 'createdAt']

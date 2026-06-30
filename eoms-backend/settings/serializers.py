from rest_framework import serializers
from settings.models import SystemSetting

class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ["key", "value", "updated_at", "updated_by"]
        read_only_fields = ["updated_at", "updated_by"]

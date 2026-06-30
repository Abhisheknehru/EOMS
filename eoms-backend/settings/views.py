from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from settings.models import SystemSetting
from settings.serializers import SystemSettingSerializer
from audit.views import IsEOMSAdmin
from audit.services import AuditService

class SystemSettingViewSet(viewsets.ModelViewSet):
    queryset = SystemSetting.objects.all()
    serializer_class = SystemSettingSerializer
    permission_classes = [IsEOMSAdmin]
    lookup_field = "key"

    def perform_create(self, serializer):
        # Save and log audit
        setting = serializer.save(updated_by=self.request.user)
        AuditService.log(
            action="Create",
            module="Settings",
            entity_id=setting.key,
            new_value=setting.value,
            user=self.request.user
        )

    def perform_update(self, serializer):
        previous_setting = self.get_object()
        previous_value = previous_setting.value.copy() if isinstance(previous_setting.value, dict) else previous_setting.value
        
        setting = serializer.save(updated_by=self.request.user)
        
        AuditService.log(
            action="Update",
            module="Settings",
            entity_id=setting.key,
            previous_value=previous_value,
            new_value=setting.value,
            user=self.request.user
        )

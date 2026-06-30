from rest_framework import serializers
from django.contrib.auth import get_user_model
from production.models import ProductionEntry
from projects.models import Project
from masters.models import DrawingCategory

User = get_user_model()

class ProductionEntrySerializer(serializers.ModelSerializer):
    project_id = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(), source="project"
    )
    drawing_category_id = serializers.PrimaryKeyRelatedField(
        queryset=DrawingCategory.objects.all(), source="drawing_category"
    )
    
    # Read-only fields for easier frontend integration
    employee_name = serializers.SerializerMethodField()
    project_code = serializers.CharField(source="project.code", read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)
    drawing_category_code = serializers.CharField(source="drawing_category.code", read_only=True)
    drawing_category_name = serializers.CharField(source="drawing_category.name", read_only=True)
    approved_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ProductionEntry
        fields = [
            "id",
            "employee",
            "employee_name",
            "project_id",
            "project_code",
            "project_name",
            "drawing_category_id",
            "drawing_category_code",
            "drawing_category_name",
            "date",
            "quantity",
            "tonnage",
            "remarks",
            "status",
            "approved_by",
            "approved_by_name",
            "rejection_reason",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "employee",
            "status",
            "approved_by",
            "created_at",
            "updated_at",
        ]

    def get_employee_name(self, obj):
        return f"{obj.employee.first_name} {obj.employee.last_name}".strip() or obj.employee.email

    def get_approved_by_name(self, obj):
        if obj.approved_by:
            return f"{obj.approved_by.first_name} {obj.approved_by.last_name}".strip() or obj.approved_by.email
        return None

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")
        return value

    def validate_tonnage(self, value):
        if value <= 0.0:
            raise serializers.ValidationError("Tonnage must be greater than zero.")
        return value

    def create(self, validated_data):
        # Set employee to the currently logged in user automatically
        request = self.context.get("request")
        if request and request.user:
            validated_data["employee"] = request.user
        return super().create(validated_data)

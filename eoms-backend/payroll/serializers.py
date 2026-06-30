from rest_framework import serializers
from django.contrib.auth import get_user_model
from payroll.models import SalaryStructure, Payslip

User = get_user_model()

class SalaryStructureSerializer(serializers.ModelSerializer):
    employee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="employee"
    )

    class Meta:
        model = SalaryStructure
        fields = [
            "id",
            "employee_id",
            "basic_salary",
            "hra",
            "conveyance_allowance",
            "special_allowance",
            "pf_deduction",
            "esi_deduction",
            "tds_tax_deduction",
            "overtime_hourly_rate",
        ]

class PayslipSerializer(serializers.ModelSerializer):
    employee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="employee"
    )

    class Meta:
        model = Payslip
        fields = [
            "id",
            "employee_id",
            "period",
            "gross_earnings",
            "gross_deductions",
            "net_salary",
            "overtime_pay",
            "bonus",
            "status",
            "paid_date",
        ]

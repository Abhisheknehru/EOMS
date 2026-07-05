from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from payroll.models import SalaryStructure, Payslip
from payroll.serializers import SalaryStructureSerializer, PayslipSerializer
from attendance.models import AttendanceRecord, LeaveRequest
from decimal import Decimal
import datetime

User = get_user_model()

class SalaryStructureViewSet(viewsets.ModelViewSet):
    queryset = SalaryStructure.objects.all()
    serializer_class = SalaryStructureSerializer
    permission_classes = [IsAuthenticated]

class PayslipViewSet(viewsets.ModelViewSet):
    queryset = Payslip.objects.all()
    serializer_class = PayslipSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["post"])
    @transaction.atomic
    def generate(self, request):
        period = request.data.get("period", "June 2026")
        
        # Parse period (e.g., 'June 2026')
        months_map = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
            'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        
        try:
            parts = period.split()
            month_name = parts[0].lower()
            year = int(parts[1])
            month = months_map.get(month_name, 6)
        except Exception:
            month = 6
            year = 2026

        # Get all users who have a salary structure
        structures = SalaryStructure.objects.all()
        generated_payslips = []

        for struct in structures:
            employee = struct.employee

            # 1. Calculate Overtime Hours from AttendanceRecords
            attendance_records = AttendanceRecord.objects.filter(
                employee=employee,
                date__year=year,
                date__month=month
            )
            total_ot_hours = sum(rec.overtime_hours for rec in attendance_records)
            overtime_pay = Decimal(total_ot_hours) * struct.overtime_hourly_rate

            # 2. Count Unpaid Leave Days approved in this month
            # For simplicity, filter leave requests that start in the month and are Unpaid + Approved
            leaves = LeaveRequest.objects.filter(
                employee=employee,
                leave_type="Unpaid",
                status="Approved",
                start_date__year=year,
                start_date__month=month
            )
            unpaid_days = sum(l.days_count for l in leaves)
            unpaid_deduction = (struct.basic_salary / Decimal(30)) * Decimal(unpaid_days)

            # 3. Calculate Earnings and Deductions
            gross_earnings = (
                struct.basic_salary +
                struct.hra +
                struct.special_allowance +
                struct.conveyance_allowance +
                overtime_pay
            )
            
            gross_deductions = (
                struct.pf_deduction +
                struct.esi_deduction +
                struct.tds_tax_deduction +
                unpaid_deduction
            )
            
            net_salary = max(Decimal(0), gross_earnings - gross_deductions)

            # 4. Create or Update Payslip
            payslip, created = Payslip.objects.update_or_create(
                employee=employee,
                period=period,
                defaults={
                    "gross_earnings": gross_earnings,
                    "gross_deductions": gross_deductions,
                    "net_salary": net_salary,
                    "overtime_pay": overtime_pay,
                    "bonus": Decimal(0.0),
                    "status": "Processing",
                    "paid_date": None
                }
            )
            generated_payslips.append(payslip)
            
            # Trigger notification for the employee
            try:
                from notifications.utils import create_notification
                create_notification(
                    user=employee.user,
                    title="💰 Payslip Generated",
                    message=f"Payslip for {period} is available.",
                    notification_type="payslip_generated",
                    module="payroll",
                    reference_id=str(payslip.id)
                )
            except Exception:
                pass

        # Notify admins that payroll is processed
        try:
            from notifications.utils import notify_all_admins
            notify_all_admins(
                title="💰 Payroll Processed",
                message=f"Payroll for {period} has been processed.",
                notification_type="payroll_processed",
                module="payroll"
            )
        except Exception:
            pass

        serializer = self.get_serializer(generated_payslips, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

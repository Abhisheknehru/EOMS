import csv
import datetime
from django.http import HttpResponse
from django.db.models import Sum, Count, Q
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from rest_framework.pagination import PageNumberPagination

from employees.models import Employee
from projects.models import Project, ProjectAssignment
from attendance.models import AttendanceRecord, LeaveRequest
from production.models import ProductionEntry
from documents.models import Revision, RevisionCharge, Document
from dashboard.services import ProductivityCalculationService

User = get_user_model()

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_size_query_param = 100

def get_paginated_or_csv_response(request, queryset, serializer_class, filename, headers, row_mapper):
    """
    Utility helper to either return a paginated JSON response
    or stream a CSV file if ?export=csv is set.
    """
    export_format = request.query_params.get("export")
    if export_format == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}_{datetime.date.today()}.csv"'
        writer = csv.writer(response)
        writer.writerow(headers)
        for obj in queryset:
            writer.writerow(row_mapper(obj))
        return response

    paginator = StandardResultsSetPagination()
    paginated_qs = paginator.paginate_queryset(queryset, request)
    serializer = serializer_class(paginated_qs, many=True)
    return paginator.get_paginated_response(serializer.data)


# Serializers
from rest_framework import serializers

class ReportEmployeeSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="employee_profile.department.name", read_only=True)
    section_name = serializers.CharField(source="employee_profile.section.name", read_only=True)
    employee_code = serializers.CharField(source="employee_profile.employee_code", read_only=True)
    full_name = serializers.CharField(source="get_full_name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "employee_code", "full_name", "email", "department_name", "section_name", "date_joined", "is_active"]

class ReportAttendanceSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source="employee.employee_profile.employee_code", read_only=True)
    employee_name = serializers.CharField(source="employee.get_full_name", read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = ["id", "employee_code", "employee_name", "date", "status", "check_in", "check_out", "working_hours", "overtime_hours", "is_late", "is_early_exit"]

class ReportLeaveSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source="employee.employee_profile.employee_code", read_only=True)
    employee_name = serializers.CharField(source="employee.get_full_name", read_only=True)
    approved_by_email = serializers.CharField(source="approved_by.email", read_only=True)

    class Meta:
        model = LeaveRequest
        fields = ["id", "employee_code", "employee_name", "leave_type", "start_date", "end_date", "days_count", "reason", "status", "approved_by_email"]

class ReportProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "code", "name", "client", "start_date", "end_date", "status", "budget", "spent"]

class ReportProductionSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source="employee.employee_profile.employee_code", read_only=True)
    employee_name = serializers.CharField(source="employee.get_full_name", read_only=True)
    project_code = serializers.CharField(source="project.code", read_only=True)
    drawing_category_name = serializers.CharField(source="drawing_category.name", read_only=True)

    class Meta:
        model = ProductionEntry
        fields = ["id", "date", "employee_code", "employee_name", "project_code", "drawing_category_name", "quantity", "tonnage", "status"]

class ReportRevisionSerializer(serializers.ModelSerializer):
    document_number = serializers.CharField(source="document.document_number", read_only=True)
    document_title = serializers.CharField(source="document.title", read_only=True)
    requested_by_email = serializers.CharField(source="requested_by.email", read_only=True)
    approved_by_email = serializers.CharField(source="approved_by.email", read_only=True)

    class Meta:
        model = Revision
        fields = ["id", "document_number", "document_title", "revision_number", "revision_reason", "requested_by_email", "approved_by_email", "status", "effective_date"]

class ReportBillingSerializer(serializers.ModelSerializer):
    document_number = serializers.CharField(source="revision.document.document_number", read_only=True)
    document_title = serializers.CharField(source="revision.document.title", read_only=True)
    revision_number = serializers.IntegerField(source="revision.revision_number", read_only=True)

    class Meta:
        model = RevisionCharge
        fields = ["id", "document_number", "document_title", "revision_number", "charge_amount", "currency", "charge_reason", "payment_status", "invoice_reference"]


# Report API Views
class EmployeeReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = User.objects.all().select_related("employee_profile__department", "employee_profile__section")
        
        # Search
        q = request.query_params.get("q")
        if q:
            queryset = queryset.filter(Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(employee_profile__employee_code__icontains=q))
            
        # Filters
        dept_id = request.query_params.get("department")
        sect_id = request.query_params.get("section")
        is_active = request.query_params.get("is_active")
        
        if dept_id:
            queryset = queryset.filter(employee_profile__department_id=dept_id)
        if sect_id:
            queryset = queryset.filter(employee_profile__section_id=sect_id)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == "true")

        headers = ["Employee Code", "Full Name", "Email", "Department", "Section", "Date Joined", "Active"]
        def row_mapper(user):
            profile = getattr(user, "employee_profile", None)
            return [
                profile.employee_code if profile else "",
                user.get_full_name(),
                user.email,
                profile.department.name if (profile and profile.department) else "",
                profile.section.name if (profile and profile.section) else "",
                user.date_joined.strftime("%Y-%m-%d"),
                "Active" if user.is_active else "Inactive"
            ]

        return get_paginated_or_csv_response(request, queryset, ReportEmployeeSerializer, "employees_report", headers, row_mapper)


class AttendanceReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = AttendanceRecord.objects.all().select_related("employee__employee_profile")
        
        # Filters
        employee_id = request.query_params.get("employee")
        status_filter = request.query_params.get("status")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        
        if employee_id:
            queryset = queryset.filter(employee_id=employee_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)

        headers = ["Employee Code", "Employee Name", "Date", "Status", "Check-In", "Check-Out", "Working Hours", "Overtime Hours", "Late", "Early Exit"]
        def row_mapper(record):
            profile = getattr(record.employee, "employee_profile", None)
            return [
                profile.employee_code if profile else "",
                record.employee.get_full_name(),
                record.date.strftime("%Y-%m-%d"),
                record.status,
                record.check_in.strftime("%H:%M:%S") if record.check_in else "",
                record.check_out.strftime("%H:%M:%S") if record.check_out else "",
                record.working_hours,
                record.overtime_hours,
                "Yes" if record.is_late else "No",
                "Yes" if record.is_early_exit else "No"
            ]

        return get_paginated_or_csv_response(request, queryset, ReportAttendanceSerializer, "attendance_report", headers, row_mapper)


class LeaveReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = LeaveRequest.objects.all().select_related("employee__employee_profile", "approved_by")
        
        # Filters
        employee_id = request.query_params.get("employee")
        status_filter = request.query_params.get("status")
        leave_type = request.query_params.get("leave_type")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        
        if employee_id:
            queryset = queryset.filter(employee_id=employee_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if leave_type:
            queryset = queryset.filter(leave_type=leave_type)
        if start_date:
            queryset = queryset.filter(start_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(end_date__lte=end_date)

        headers = ["Employee Code", "Employee Name", "Leave Type", "Start Date", "End Date", "Days Count", "Reason", "Status", "Approved By"]
        def row_mapper(leave):
            profile = getattr(leave.employee, "employee_profile", None)
            return [
                profile.employee_code if profile else "",
                leave.employee.get_full_name(),
                leave.leave_type,
                leave.start_date.strftime("%Y-%m-%d"),
                leave.end_date.strftime("%Y-%m-%d"),
                leave.days_count,
                leave.reason,
                leave.status,
                leave.approved_by.email if leave.approved_by else ""
            ]

        return get_paginated_or_csv_response(request, queryset, ReportLeaveSerializer, "leave_report", headers, row_mapper)


class ProjectReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = Project.objects.all()
        
        # Search
        q = request.query_params.get("q")
        if q:
            queryset = queryset.filter(Q(code__icontains=q) | Q(name__icontains=q) | Q(client__icontains=q))
            
        # Filters
        status_filter = request.query_params.get("status")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if start_date:
            queryset = queryset.filter(start_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(end_date__lte=end_date)

        headers = ["Project Code", "Project Name", "Client", "Start Date", "End Date", "Status", "Budget", "Spent"]
        def row_mapper(proj):
            return [
                proj.code,
                proj.name,
                proj.client,
                proj.start_date.strftime("%Y-%m-%d"),
                proj.end_date.strftime("%Y-%m-%d"),
                proj.status,
                float(proj.budget) if proj.budget else 0.0,
                float(proj.spent) if proj.spent else 0.0
            ]

        return get_paginated_or_csv_response(request, queryset, ReportProjectSerializer, "projects_report", headers, row_mapper)


class ProductionReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = ProductionEntry.objects.all().select_related("employee__employee_profile", "project", "drawing_category")
        
        # Filters
        employee_id = request.query_params.get("employee")
        project_id = request.query_params.get("project")
        status_filter = request.query_params.get("status")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        
        if employee_id:
            queryset = queryset.filter(employee_id=employee_id)
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)

        headers = ["Date", "Employee Code", "Employee Name", "Project Code", "Drawing Category", "Quantity", "Tonnage", "Status"]
        def row_mapper(entry):
            profile = getattr(entry.employee, "employee_profile", None)
            return [
                entry.date.strftime("%Y-%m-%d"),
                profile.employee_code if profile else "",
                entry.employee.get_full_name(),
                entry.project.code,
                entry.drawing_category.name,
                entry.quantity,
                entry.tonnage,
                entry.status
            ]

        return get_paginated_or_csv_response(request, queryset, ReportProductionSerializer, "production_report", headers, row_mapper)


class DocumentRevisionReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = Revision.objects.all().select_related("document", "requested_by", "approved_by")
        
        # Search
        q = request.query_params.get("q")
        if q:
            queryset = queryset.filter(Q(document__document_number__icontains=q) | Q(document__title__icontains=q))
            
        # Filters
        project_id = request.query_params.get("project")
        status_filter = request.query_params.get("status")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        
        if project_id:
            queryset = queryset.filter(document__project_id=project_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if start_date:
            queryset = queryset.filter(effective_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(effective_date__lte=end_date)

        headers = ["Document Number", "Title", "Revision Number", "Reason", "Requested By", "Approved By", "Status", "Effective Date"]
        def row_mapper(rev):
            return [
                rev.document.document_number,
                rev.document.title,
                rev.revision_number,
                rev.revision_reason,
                rev.requested_by.email,
                rev.approved_by.email if rev.approved_by else "",
                rev.status,
                rev.effective_date.strftime("%Y-%m-%d") if rev.effective_date else ""
            ]

        return get_paginated_or_csv_response(request, queryset, ReportRevisionSerializer, "document_revisions_report", headers, row_mapper)


class RevisionBillingReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = RevisionCharge.objects.all().select_related("revision__document")
        
        # Filters
        payment_status = request.query_params.get("payment_status")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        
        if payment_status:
            queryset = queryset.filter(payment_status=payment_status)
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)

        headers = ["Document Number", "Title", "Revision Number", "Charge Amount", "Currency", "Reason", "Payment Status", "Invoice Reference"]
        def row_mapper(charge):
            return [
                charge.revision.document.document_number,
                charge.revision.document.title,
                charge.revision.revision_number,
                float(charge.charge_amount),
                charge.currency,
                charge.charge_reason,
                charge.payment_status,
                charge.invoice_reference or ""
            ]

        return get_paginated_or_csv_response(request, queryset, ReportBillingSerializer, "revision_billing_report", headers, row_mapper)


class ProductivityReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Admin / Manager only
        if not (request.user.is_superuser or request.user.has_role("Manager") or request.user.has_role("Admin")):
            return Response({"error": "Unauthorized access."}, status=status.HTTP_403_FORBIDDEN)

        employees = User.objects.filter(is_active=True).select_related("employee_profile__department", "employee_profile__section")
        
        dept_id = request.query_params.get("department")
        sect_id = request.query_params.get("section")
        if dept_id:
            employees = employees.filter(employee_profile__department_id=dept_id)
        if sect_id:
            employees = employees.filter(employee_profile__section_id=sect_id)

        rows = []
        for emp in employees:
            profile = getattr(emp, "employee_profile", None)
            code = profile.employee_code if profile else ""
            name = emp.get_full_name()
            
            # Active assignments
            assigns = ProjectAssignment.objects.filter(employee=emp)
            alloc_count = assigns.count()
            total_alloc = assigns.aggregate(total=Sum("allocation_percentage")).get("total") or 0.0
            
            # Total Approved Tonnage
            total_tons = ProductionEntry.objects.filter(
                employee=emp,
                status="Approved"
            ).aggregate(total=Sum("tonnage")).get("total") or 0.0
            
            score = ProductivityCalculationService.calculate_productivity(
                approved_tonnage=total_tons,
                allocation_percentage=total_alloc
            )
            
            rows.append({
                "employee_code": code,
                "employee_name": name,
                "assignments_count": alloc_count,
                "total_allocation": total_alloc,
                "total_tonnage": round(total_tons, 2),
                "productivity_score": score
            })

        export_format = request.query_params.get("export")
        if export_format == "csv":
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = f'attachment; filename="productivity_report_{datetime.date.today()}.csv"'
            writer = csv.writer(response)
            writer.writerow(["Employee Code", "Employee Name", "Assignments Count", "Total Allocation %", "Total Approved Tonnage", "Productivity Score"])
            for r in rows:
                writer.writerow([r["employee_code"], r["employee_name"], r["assignments_count"], r["total_allocation"], r["total_tonnage"], r["productivity_score"]])
            return response

        # Paginate results
        paginator = StandardResultsSetPagination()
        paginated_rows = paginator.paginate_queryset(rows, request)
        return paginator.get_paginated_response(paginated_rows)

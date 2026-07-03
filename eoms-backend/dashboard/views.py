from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.utils import timezone
from django.db.models import Sum, Count, Q
from django.contrib.auth import get_user_model
import datetime

from employees.models import Employee
from projects.models import Project, ProjectAssignment
from attendance.models import AttendanceRecord, LeaveRequest
from production.models import ProductionEntry
from documents.models import DocumentApproval, RevisionCharge, Document
from dashboard.services import ProductivityCalculationService

User = get_user_model()

class AdminDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # RBAC Check
        admin_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Admin"]
        if not (request.user.is_superuser or any(request.user.has_role(r) for r in admin_roles)):
            return Response({"error": "Admin access required."}, status=status.HTTP_403_FORBIDDEN)

        today = timezone.localdate()
        start_of_month = today.replace(day=1)
        
        # 1. KPIs
        total_employees = User.objects.filter(is_active=True).count()
        active_projects = Project.objects.filter(status="Active").count()
        today_attendance = AttendanceRecord.objects.filter(date=today, status="Present").count()
        
        # Pending approvals
        pending_leaves = LeaveRequest.objects.filter(status="Pending").count()
        pending_production = ProductionEntry.objects.filter(status="Submitted").count()
        pending_docs = DocumentApproval.objects.filter(approval_status="Pending").count()
        
        # 2. Production Summary (current month)
        prod_stats = ProductionEntry.objects.filter(
            status="Approved",
            date__gte=start_of_month,
            date__lte=today
        ).aggregate(
            total_qty=Sum("quantity"),
            total_tons=Sum("tonnage")
        )
        
        # 3. Revision charges
        charge_stats = RevisionCharge.objects.aggregate(
            pending_amt=Sum("charge_amount", filter=Q(payment_status="Pending")),
            paid_amt=Sum("charge_amount", filter=Q(payment_status="Paid"))
        ) if hasattr(RevisionCharge, "objects") else {"pending_amt": 0.0, "paid_amt": 0.0}

        # Handle None values
        total_qty = prod_stats.get("total_qty") or 0
        total_tons = prod_stats.get("total_tons") or 0.0
        pending_amt = charge_stats.get("pending_amt") or 0.0
        paid_amt = charge_stats.get("paid_amt") or 0.0

        # 4. Chart Data: Monthly production (last 6 months)
        monthly_production = []
        for i in range(5, -1, -1):
            check_date = today - datetime.timedelta(days=i*30)
            m_start = check_date.replace(day=1)
            # Find end of month
            if m_start.month == 12:
                m_end = m_start.replace(year=m_start.year + 1, month=1, day=1) - datetime.timedelta(days=1)
            else:
                m_end = m_start.replace(month=m_start.month + 1, day=1) - datetime.timedelta(days=1)
                
            m_stats = ProductionEntry.objects.filter(
                status="Approved",
                date__gte=m_start,
                date__lte=m_end
            ).aggregate(qty=Sum("quantity"), tons=Sum("tonnage"))
            
            monthly_production.append({
                "month": m_start.strftime("%B %Y"),
                "quantity": m_stats.get("qty") or 0,
                "tonnage": round(m_stats.get("tons") or 0.0, 2)
            })

        payload = {
            "kpis": {
                "total_employees": total_employees,
                "active_projects": active_projects,
                "today_attendance": today_attendance,
                "pending_approvals": {
                    "leaves": pending_leaves,
                    "production": pending_production,
                    "documents": pending_docs,
                    "total": pending_leaves + pending_production + pending_docs
                }
            },
            "production_summary": {
                "total_quantity": total_qty,
                "total_tonnage": round(total_tons, 2)
            },
            "billing_summary": {
                "pending_amount": float(pending_amt),
                "paid_amount": float(paid_amt)
            },
            "charts": {
                "monthly_production": monthly_production
            }
        }
        return Response(payload)


class ManagerDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        admin_roles = ["System Admin", "Managing Director", "Operations Manager", "Technical Manager", "Admin"]
        manager_roles = ["Project Manager", "Section Manager", "Assistant Section Manager", "Manager"]

        if not (user.is_superuser or any(user.has_role(r) for r in manager_roles + admin_roles)):
            return Response({"error": "Manager access required."}, status=status.HTTP_403_FORBIDDEN)

        today = timezone.localdate()
        start_of_month = today.replace(day=1)
        
        # Determine manager's project IDs and team member IDs based on roles
        if user.is_superuser or any(user.has_role(r) for r in admin_roles):
            # Global management sees all projects and all employees
            manager_project_ids = list(Project.objects.all().values_list("id", flat=True))
            team_member_ids = list(User.objects.filter(is_active=True).values_list("id", flat=True))
            team_assignments = ProjectAssignment.objects.all()
        elif user.has_role("Section Manager"):
            # Section Managers see their section's projects and employees
            if hasattr(user, "employee_profile") and user.employee_profile.section:
                section_emp_ids = list(Employee.objects.filter(section=user.employee_profile.section).values_list("user_id", flat=True))
                section_emp_ids.append(user.id)
                manager_project_ids = list(ProjectAssignment.objects.filter(employee_id__in=section_emp_ids).values_list("project_id", flat=True).distinct())
                team_member_ids = list(set(section_emp_ids))
                team_assignments = ProjectAssignment.objects.filter(employee_id__in=team_member_ids)
            else:
                manager_project_ids = []
                team_member_ids = []
                team_assignments = ProjectAssignment.objects.none()
        else:
            # Project Managers / Assistant Section Managers see their assigned projects and members
            manager_assignments = ProjectAssignment.objects.filter(employee=user)
            manager_project_ids = list(manager_assignments.values_list("project_id", flat=True))
            team_assignments = ProjectAssignment.objects.filter(project_id__in=manager_project_ids)
            team_member_ids = list(team_assignments.values_list("employee_id", flat=True).distinct())
        
        # 1. Team Attendance today
        total_team_members = len(team_member_ids)
        team_present = AttendanceRecord.objects.filter(
            employee_id__in=team_member_ids,
            date=today,
            status="Present"
        ).count()
        
        # 2. Pending Approvals under manager's domain
        pending_production = ProductionEntry.objects.filter(
            status="Submitted",
            project_id__in=manager_project_ids
        ).count()
        
        pending_docs = DocumentApproval.objects.filter(
            approval_status="Pending",
            reviewer=request.user
        ).count()

        # 3. Team Productivity calculation
        # Sum of tonnage in this month by team members
        team_tonnage = ProductionEntry.objects.filter(
            employee_id__in=team_member_ids,
            status="Approved",
            date__gte=start_of_month,
            date__lte=today
        ).aggregate(total_tons=Sum("tonnage")).get("total_tons") or 0.0
        
        # Average allocation
        avg_allocation = team_assignments.aggregate(avg_alloc=Sum("allocation_percentage")).get("avg_alloc") or 100.0
        if total_team_members > 0:
            avg_allocation = avg_allocation / total_team_members

        productivity_score = ProductivityCalculationService.calculate_productivity(
            approved_tonnage=team_tonnage,
            allocation_percentage=avg_allocation
        )

        payload = {
            "kpis": {
                "team_size": total_team_members,
                "team_present_today": team_present,
                "pending_production_approvals": pending_production,
                "pending_document_approvals": pending_docs,
                "team_productivity_score": productivity_score
            },
            "team_attendance_summary": {
                "present": team_present,
                "absent": max(0, total_team_members - team_present)
            }
        }
        return Response(payload)


class EmployeeDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        today = timezone.localdate()
        start_of_month = today.replace(day=1)

        # 1. Today's attendance status
        attendance = AttendanceRecord.objects.filter(employee=request.user, date=today).first()
        attendance_status = {
            "status": attendance.status if attendance else "Not Clocked In",
            "check_in": attendance.check_in.strftime("%H:%M:%S") if (attendance and attendance.check_in) else None,
            "check_out": attendance.check_out.strftime("%H:%M:%S") if (attendance and attendance.check_out) else None,
            "working_hours": attendance.working_hours if attendance else 0.0
        }

        # 2. Assigned projects
        assignments = ProjectAssignment.objects.filter(employee=request.user).select_related("project")
        assigned_projects = [{
            "project_code": assign.project.code,
            "project_name": assign.project.name,
            "role": assign.role,
            "allocation": assign.allocation_percentage
        } for assign in assignments]

        # 3. Production Summary
        prod_stats = ProductionEntry.objects.filter(
            employee=request.user,
            status="Approved",
            date__gte=start_of_month,
            date__lte=today
        ).aggregate(qty=Sum("quantity"), tons=Sum("tonnage"))
        
        # 4. Leave Status (counts)
        leave_stats = LeaveRequest.objects.filter(employee=request.user).aggregate(
            approved=Count("id", filter=Q(status="Approved")),
            pending=Count("id", filter=Q(status="Pending")),
            rejected=Count("id", filter=Q(status="Rejected"))
        )

        # 5. Recent documents (last 5)
        project_ids = assignments.values_list("project_id", flat=True)
        recent_docs = Document.objects.filter(project_id__in=project_ids).order_by("-upload_date")[:5]
            
        recent_docs_list = [{
            "document_number": doc.document_number,
            "title": doc.title,
            "type": doc.document_type,
            "status": doc.status,
            "upload_date": doc.upload_date.strftime("%Y-%m-%d")
        } for doc in recent_docs]

        payload = {
            "today_attendance": attendance_status,
            "assigned_projects": assigned_projects,
            "production_summary": {
                "total_quantity": prod_stats.get("qty") or 0,
                "total_tonnage": round(prod_stats.get("tons") or 0.0, 2)
            },
            "leave_status": leave_stats,
            "recent_documents": recent_docs_list
        }
        return Response(payload)

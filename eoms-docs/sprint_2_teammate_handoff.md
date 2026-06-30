# Sprint 2 (Projects, Attendance & Payroll) - Handover & Requirements

The UI for Sprint 2 is already beautifully built in Next.js, but it is currently powered by hardcoded mock data (`mockEnterpriseData.ts`). 

To officially complete Sprint 2, the following engineering tasks must be completed in the Django backend and wired to the React frontend:

---

## 1. Projects App (`projects/`)
Run `python manage.py startapp projects` and add to `INSTALLED_APPS`.

### Models (inherit from `core.models.BaseModel`)
1. **Project**
   - `code`: CharField (unique, e.g., 'PRJ-DEL-10')
   - `name`: CharField
   - `client`: CharField
   - `start_date`: DateField
   - `end_date`: DateField
   - `status`: CharField (choices: Active, At Risk, Completed, On Hold, Planned)
   - `budget`: DecimalField (optional)
   - `spent`: DecimalField (optional)

2. **ProjectAssignment**
   - `project`: ForeignKey to `Project`
   - `employee`: ForeignKey to `users.User`
   - `role`: CharField (e.g., Lead Engineer, Structural Detailer, Checker)
   - `allocation_percentage`: IntegerField (0-100)
   - `assigned_date`: DateField (auto_now_add=True)

### APIs & Integration
- **Backend:** Create ViewSets for `Project` and `ProjectAssignment` (GET, POST, PATCH, DELETE).
- **Frontend (`projects/page.tsx`):** Replace mock `ENTERPRISE_PROJECTS` and `ENTERPRISE_ASSIGNMENTS` with a real Axios API client (`src/lib/api/projects.ts`). Wire the "Create Project" and "Assign Staff" modals.

---

## 2. Attendance & Leave App (`attendance/`)
Run `python manage.py startapp attendance` and add to `INSTALLED_APPS`.

### Models (inherit from `core.models.BaseModel`)
1. **AttendanceRecord**
   - `employee`: ForeignKey to `users.User`
   - `date`: DateField
   - `status`: CharField (choices: Present, Work From Home, On Leave, Absent, Half Day)
   - `check_in`: TimeField (null=True)
   - `check_out`: TimeField (null=True)
   - `working_hours`: FloatField (default=0.0)
   - `overtime_hours`: FloatField (default=0.0)
   - `is_late`: BooleanField (default=False)
   - `is_early_exit`: BooleanField (default=False)
   - `remarks`: TextField(blank=True)

2. **LeaveRequest**
   - `employee`: ForeignKey to `users.User`
   - `leave_type`: CharField (Casual, Sick, Earned, Unpaid)
   - `start_date`: DateField
   - `end_date`: DateField
   - `days_count`: IntegerField
   - `reason`: TextField
   - `status`: CharField (Pending, Approved, Rejected)
   - `rejection_reason`: TextField(blank=True)
   - `approved_by`: ForeignKey to `users.User` (null=True)

### APIs & Integration
- **Backend:** Create ViewSets for Attendance tracking and Leave workflow (with custom `@action` decorators for `approve` and `reject`).
- **Frontend (`attendance/page.tsx`):** Replace mock `ENTERPRISE_ATTENDANCE` and `ENTERPRISE_LEAVES` with an Axios client (`src/lib/api/attendance.ts`). Wire the "Leave Approval Desk" buttons to hit the backend.

---

## 3. Payroll App (`payroll/`)
Run `python manage.py startapp payroll` and add to `INSTALLED_APPS`.

### Models (inherit from `core.models.BaseModel`)
1. **SalaryStructure**
   - `employee`: OneToOneField to `users.User`
   - `basic_salary`: DecimalField
   - `hra`: DecimalField
   - `special_allowance`: DecimalField
   - `conveyance_allowance`: DecimalField
   - `pf_deduction`: DecimalField
   - `esi_deduction`: DecimalField
   - `tds_tax_deduction`: DecimalField
   - `overtime_hourly_rate`: DecimalField

2. **Payslip**
   - `employee`: ForeignKey to `users.User`
   - `period`: CharField (e.g., 'June 2026')
   - `gross_earnings`: DecimalField
   - `gross_deductions`: DecimalField
   - `net_salary`: DecimalField
   - `overtime_pay`: DecimalField(default=0)
   - `bonus`: DecimalField(default=0)
   - `status`: CharField (Processing, Paid, Failed)
   - `paid_date`: DateField(null=True)

### APIs & Integration
- **Backend:** Create ViewSets to assign Salary Structures and automatically generate Payslips based on Attendance & Leaves.
- **Frontend (`payroll/page.tsx`):** Replace mock `ENTERPRISE_SALARIES` and `ENTERPRISE_PAYSLIPS` with an Axios client (`src/lib/api/payroll.ts`). Wire the Payslip Register and Salary Structures tabs to fetch real database metrics.

import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
django.setup()

from django.contrib.auth import get_user_model
from rbac.models import Role, UserRole
from masters.models import Department, Section, Team
from employees.models import Employee
from projects.models import Project, ProjectAssignment

User = get_user_model()

def create_demo_data():
    print("Creating Demo Data...")

    # 1. Masters Data
    dept, _ = Department.objects.get_or_create(code="ENG", defaults={"name": "Engineering"})
    sec_steel, _ = Section.objects.get_or_create(code="STEEL", defaults={"name": "Steel Detailing"})
    
    # We will create Team Managers later, for now just create teams
    team_alpha, _ = Team.objects.get_or_create(name="Alpha Team", defaults={"section": sec_steel})
    team_beta, _ = Team.objects.get_or_create(name="Beta Team", defaults={"section": sec_steel})

    # 2. Users & Profiles
    roles = {r.name: r for r in Role.objects.all()}

    def make_emp(email, fname, lname, code, dept_obj, sec_obj, team_obj, role_name):
        user, _ = User.objects.get_or_create(email=email, defaults={
            "first_name": fname, "last_name": lname, "password": "pbkdf2_sha256$720000$hM6FqY4N3V6Y$aUjE+qR4QG0M8VwB0u2J7D5O4H8Y2c7E7K4A5J3L3M="
        })
        # Set password properly (EOMSUser@1234!)
        user.set_password("EOMSUser@1234!")
        user.save()
        
        emp, _ = Employee.objects.get_or_create(user=user, defaults={
            "employee_code": code,
            "department": dept_obj,
            "section": sec_obj,
            "team": team_obj,
        })
        emp.team = team_obj
        emp.save()

        if role_name in roles:
            UserRole.objects.get_or_create(user=user, role=roles[role_name], defaults={"is_active": True})
        return user

    md = make_emp("md@jasper.com", "John", "Doe", "DEMO-EMP-001", dept, None, None, "Managing Director")
    sec_mgr = make_emp("secmgr@jasper.com", "Sarah", "Connor", "DEMO-EMP-002", dept, sec_steel, None, "Section Manager")
    
    checker_alpha = make_emp("checker.a@jasper.com", "Alice", "Smith", "DEMO-EMP-003", dept, sec_steel, team_alpha, "Checker")
    team_alpha.manager = checker_alpha
    team_alpha.save()

    draftsman = make_emp("draftsman@jasper.com", "Dave", "Draft", "DEMO-EMP-004", dept, sec_steel, team_alpha, "Draftsman")

    import datetime
    today = datetime.date.today()
    end_date = today + datetime.timedelta(days=180)

    p1, _ = Project.objects.get_or_create(code="PRJ-100", defaults={"name": "Dubai Mall Extension", "client": "Emaar", "status": "Active", "start_date": today, "end_date": end_date})
    p2, _ = Project.objects.get_or_create(code="PRJ-101", defaults={"name": "Qatar Stadium", "client": "QFA", "status": "Active", "start_date": today, "end_date": end_date})

    # 4. Assignments
    ProjectAssignment.objects.get_or_create(project=p1, employee=checker_alpha, defaults={"role": "Lead", "allocation_percentage": 100})
    ProjectAssignment.objects.get_or_create(project=p1, employee=draftsman, defaults={"role": "Modeler", "allocation_percentage": 100})
    
    ProjectAssignment.objects.get_or_create(project=p2, employee=sec_mgr, defaults={"role": "Manager", "allocation_percentage": 20})

    print("Demo Data Seeded Successfully!")

if __name__ == "__main__":
    create_demo_data()

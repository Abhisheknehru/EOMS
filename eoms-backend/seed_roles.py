import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
django.setup()

from rbac.models import Role

roles = [
    ("System Admin", "SYSTEM_ADMIN"),
    ("Managing Director", "MD"),
    ("Operations Manager", "OPS_MGR"),
    ("Technical Manager", "TECH_MGR"),
    ("Project Manager", "PROJ_MGR"),
    ("Section Manager", "SEC_MGR"),
    ("Assistant Section Manager", "ASST_SEC_MGR"),
    ("Checker", "CHECKER"),
    ("Draftsman", "DRAFTSMAN"),
    ("Data Entry Operator", "DATA_ENTRY"),
    ("Document Controller", "DOC_CTRL"),
    ("HR", "HR"),
]

for role_name, code in roles:
    is_sys = (role_name == "System Admin")
    Role.objects.get_or_create(name=role_name, defaults={'code': code, 'is_system_role': is_sys})

print("Roles seeded successfully.")

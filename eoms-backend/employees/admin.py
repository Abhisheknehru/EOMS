from django.contrib import admin

from employees.models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["employee_code", "get_full_name", "get_email", "department", "section", "get_is_active"]
    search_fields = ["employee_code", "user__first_name", "user__last_name", "user__email"]
    list_filter = ["department", "section", "user__is_active"]
    raw_id_fields = ["user", "department", "section"]

    @admin.display(description="Full Name")
    def get_full_name(self, obj):
        return obj.user.get_full_name()

    @admin.display(description="Email")
    def get_email(self, obj):
        return obj.user.email

    @admin.display(description="Active", boolean=True)
    def get_is_active(self, obj):
        return obj.user.is_active

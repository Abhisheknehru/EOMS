from django.db import models
from django.conf import settings
from core.models import BaseModel

class SalaryStructure(BaseModel):
    employee = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="salary_structure"
    )
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    hra = models.DecimalField(max_digits=12, decimal_places=2)
    special_allowance = models.DecimalField(max_digits=12, decimal_places=2)
    conveyance_allowance = models.DecimalField(max_digits=12, decimal_places=2)
    pf_deduction = models.DecimalField(max_digits=12, decimal_places=2)
    esi_deduction = models.DecimalField(max_digits=12, decimal_places=2)
    tds_tax_deduction = models.DecimalField(max_digits=12, decimal_places=2)
    overtime_hourly_rate = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = "payroll_salarystructure"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Salary Structure - {self.employee.email}"

class Payslip(BaseModel):
    STATUS_CHOICES = (
        ("Processing", "Processing"),
        ("Paid", "Paid"),
        ("Failed", "Failed"),
    )

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payslips"
    )
    period = models.CharField(max_length=50)  # e.g., 'June 2026'
    gross_earnings = models.DecimalField(max_digits=12, decimal_places=2)
    gross_deductions = models.DecimalField(max_digits=12, decimal_places=2)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2)
    overtime_pay = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    bonus = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Processing")
    paid_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "payroll_payslip"
        ordering = ["-period", "-created_at"]
        unique_together = ("employee", "period")

    def __str__(self):
        return f"Payslip - {self.employee.email} - {self.period}"

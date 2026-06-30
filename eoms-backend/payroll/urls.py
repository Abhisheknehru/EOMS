from django.urls import path, include
from rest_framework.routers import DefaultRouter
from payroll.views import SalaryStructureViewSet, PayslipViewSet

app_name = "payroll"

router = DefaultRouter()
router.register("structures", SalaryStructureViewSet, basename="structure")
router.register("payslips", PayslipViewSet, basename="payslip")

urlpatterns = [
    path("", include(router.urls)),
]

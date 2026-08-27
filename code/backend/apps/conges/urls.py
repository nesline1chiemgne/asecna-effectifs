from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LeaveRequestViewSet, LeaveTypeViewSet, LeaveBalanceViewSet

router = DefaultRouter()
router.register(r'types', LeaveTypeViewSet)
router.register(r'soldes', LeaveBalanceViewSet)
router.register(r'', LeaveRequestViewSet)

urlpatterns = [path('', include(router.urls))]

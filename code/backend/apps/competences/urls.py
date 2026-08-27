from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EmployeeSkillViewSet, SkillViewSet

router = DefaultRouter()
router.register(r'skills', SkillViewSet, basename='skill')
router.register(r'', EmployeeSkillViewSet, basename='competence')

urlpatterns = [
    path('', include(router.urls)),
]

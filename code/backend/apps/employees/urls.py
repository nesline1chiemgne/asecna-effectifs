from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EmployeeViewSet, CategorieProViewSet

router = DefaultRouter()
router.register(r'categories', CategorieProViewSet)
router.register(r'', EmployeeViewSet)

urlpatterns = [path('', include(router.urls))]

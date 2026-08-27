from rest_framework.routers import DefaultRouter
from .views import (
    QuartAlternanceHebdoViewSet, PermissionTypeViewSet,
    PermissionRequestViewSet, MaladieViewSet, RappelProactifIAViewSet,
)

router = DefaultRouter()
router.register('alternance', QuartAlternanceHebdoViewSet, basename='alternance')
router.register('permission-types', PermissionTypeViewSet, basename='permission-types')
router.register('permissions', PermissionRequestViewSet, basename='permissions')
router.register('maladies', MaladieViewSet, basename='maladies')
router.register('rappels', RappelProactifIAViewSet, basename='rappels')

urlpatterns = router.urls

"""URLs pour l'organisation."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RepresentationViewSet, AgenceViewSet, UniteViewSet

router = DefaultRouter()
router.register(r'representations', RepresentationViewSet)
router.register(r'agences', AgenceViewSet)
router.register(r'unites', UniteViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ConflitViewSet,
    PropositionViewSet,
    proposer_coulissement,
    calculer_propositions,
)

router = DefaultRouter()
router.register(r'conflits', ConflitViewSet)
router.register(r'propositions', PropositionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('proposer/', proposer_coulissement, name='proposer-coulissement'),
    path('calculer/', calculer_propositions, name='calculer-propositions'),
]

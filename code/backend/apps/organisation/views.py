"""Vues REST pour l'organisation."""
from rest_framework import viewsets
from .models import Representation, Agence, Unite
from .serializers import (
    RepresentationSerializer,
    AgenceSerializer,
    UniteSerializer,
)


class RepresentationViewSet(viewsets.ModelViewSet):
    queryset = Representation.objects.filter(is_active=True)
    serializer_class = RepresentationSerializer


class AgenceViewSet(viewsets.ModelViewSet):
    queryset = Agence.objects.filter(is_active=True).select_related('representation')
    serializer_class = AgenceSerializer
    filterset_fields = ['representation', 'type_agence']


class UniteViewSet(viewsets.ModelViewSet):
    queryset = Unite.objects.filter(is_active=True).select_related('agence', 'chef_unite')
    serializer_class = UniteSerializer
    filterset_fields = ['agence']

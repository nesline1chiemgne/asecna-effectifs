"""Serializers pour l'organisation."""
from rest_framework import serializers
from .models import Representation, Agence, Unite


class RepresentationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Representation
        fields = '__all__'


class AgenceSerializer(serializers.ModelSerializer):
    representation_nom = serializers.CharField(source='representation.nom', read_only=True)

    class Meta:
        model = Agence
        fields = '__all__'


class UniteSerializer(serializers.ModelSerializer):
    agence_nom = serializers.CharField(source='agence.nom', read_only=True)
    chef_unite_nom = serializers.CharField(source='chef_unite.nom_complet', read_only=True)

    class Meta:
        model = Unite
        fields = '__all__'

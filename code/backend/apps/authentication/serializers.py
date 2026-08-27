"""Serializers pour l'authentification."""
from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer utilisateur - expose aussi les champs employee au top-level.

    Le client mobile et le frontend web ont besoin de connaitre l'unite
    d'affectation, le regime de travail et l'id de l'employee pour filtrer
    les listes (conges, missions, competences...) et personnaliser l'UI.
    """
    nom_complet = serializers.CharField(read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    employee_id = serializers.SerializerMethodField()
    unite_id = serializers.SerializerMethodField()
    unite_nom = serializers.SerializerMethodField()
    regime_travail = serializers.SerializerMethodField()
    poste = serializers.SerializerMethodField()
    date_embauche = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email',
            'nom', 'prenom', 'nom_complet',
            'matricule', 'telephone',
            'role', 'role_display',
            'is_active', 'date_joined',
            'employee_id', 'unite_id', 'unite_nom',
            'regime_travail', 'poste', 'date_embauche',
        )
        read_only_fields = ('id', 'date_joined')

    def _employee(self, obj):
        try:
            return obj.employee
        except Exception:
            return None

    def get_employee_id(self, obj):
        e = self._employee(obj)
        return e.id if e else None

    def get_unite_id(self, obj):
        e = self._employee(obj)
        return e.unite_id if e else None

    def get_unite_nom(self, obj):
        e = self._employee(obj)
        return getattr(e.unite, 'nom', None) if e else None

    def get_regime_travail(self, obj):
        e = self._employee(obj)
        return e.regime_travail if e else None

    def get_poste(self, obj):
        e = self._employee(obj)
        return e.poste if e else None

    def get_date_embauche(self, obj):
        e = self._employee(obj)
        return e.date_embauche.isoformat() if e and e.date_embauche else None

from datetime import date
from rest_framework import serializers
from .models import Skill, EmployeeSkill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'


class EmployeeSkillSerializer(serializers.ModelSerializer):
    # Affichage convivial pour le frontend
    employee_display = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    employee_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    employee_matricule = serializers.CharField(source='employee.matricule', read_only=True)
    type_competence = serializers.CharField(source='skill.code', read_only=True)
    type_competence_display = serializers.CharField(source='skill.libelle', read_only=True)
    obligatoire = serializers.BooleanField(source='skill.obligatoire_pour_atc', read_only=True)
    est_valide = serializers.SerializerMethodField()
    jours_avant_expiration = serializers.SerializerMethodField()

    class Meta:
        model = EmployeeSkill
        fields = '__all__'

    def get_est_valide(self, obj):
        if not obj.date_expiration:
            return True
        return obj.date_expiration >= date.today()

    def get_jours_avant_expiration(self, obj):
        if not obj.date_expiration:
            return None
        delta = (obj.date_expiration - date.today()).days
        return delta

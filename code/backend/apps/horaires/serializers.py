from rest_framework import serializers
from .models import (
    QuartAlternanceHebdo, PermissionType, PermissionRequest,
    Maladie, RappelProactifIA,
)


class QuartAlternanceHebdoSerializer(serializers.ModelSerializer):
    employee_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    matricule = serializers.CharField(source='employee.matricule', read_only=True)
    statut_display = serializers.CharField(source='get_statut_conformite_display', read_only=True)

    class Meta:
        model = QuartAlternanceHebdo
        fields = '__all__'


class PermissionTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PermissionType
        fields = '__all__'


class PermissionRequestSerializer(serializers.ModelSerializer):
    employee_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    matricule = serializers.CharField(source='employee.matricule', read_only=True)
    permission_type_libelle = serializers.CharField(
        source='permission_type.libelle', read_only=True
    )
    permission_type_categorie = serializers.CharField(
        source='permission_type.categorie', read_only=True
    )
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = PermissionRequest
        fields = '__all__'
        read_only_fields = ('valide_par', 'date_validation', 'created_at', 'updated_at')


class MaladieSerializer(serializers.ModelSerializer):
    employee_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    matricule = serializers.CharField(source='employee.matricule', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = Maladie
        fields = '__all__'
        read_only_fields = ('declaree_par', 'created_at', 'updated_at')

    def validate(self, data):
        date_debut = data.get('date_debut') or (self.instance and self.instance.date_debut)
        date_fin = data.get('date_fin_prevue') or (self.instance and self.instance.date_fin_prevue)
        employee = data.get('employee') or (self.instance and self.instance.employee)

        if date_debut and date_fin and date_fin < date_debut:
            raise serializers.ValidationError(
                'La date de fin prevue ne peut pas etre anterieure a la date de debut.'
            )

        if employee and date_debut:
            date_fin_check = date_fin or date_debut

            # Chevauchement conge
            try:
                from apps.conges.models import LeaveRequest
                c = LeaveRequest.objects.filter(
                    employee=employee,
                    statut__in=['en_attente', 'en_attente_chef', 'validee', 'en_cours'],
                    date_debut__lte=date_fin_check,
                    date_fin__gte=date_debut,
                ).first()
                if c:
                    raise serializers.ValidationError(
                        f"Impossible : {employee.user.nom_complet} est en conge du "
                        f"{c.date_debut:%d/%m/%Y} au {c.date_fin:%d/%m/%Y}."
                    )
            except (ImportError, LookupError):
                pass

            # Chevauchement mission
            try:
                from apps.missions.models import Mission
                m = Mission.objects.filter(
                    employee=employee,
                    statut__in=['planifiee', 'en_cours', 'validee'],
                    date_debut__lte=date_fin_check,
                    date_fin__gte=date_debut,
                ).first()
                if m:
                    raise serializers.ValidationError(
                        f"Impossible : {employee.user.nom_complet} est en mission du "
                        f"{m.date_debut:%d/%m/%Y} au {m.date_fin:%d/%m/%Y}."
                    )
            except (ImportError, LookupError):
                pass

            # Deja une maladie en cours ?
            from .models import Maladie
            existe = Maladie.objects.filter(
                employee=employee,
                statut__in=['declaree', 'en_cours'],
            )
            if self.instance:
                existe = existe.exclude(pk=self.instance.pk)
            if existe.exists():
                raise serializers.ValidationError(
                    f"{employee.user.nom_complet} a deja un arret maladie en cours. "
                    f"Cloturez-le avant d'en declarer un nouveau."
                )
        return data

    def to_representation(self, instance):
        # Statut calcule dynamiquement :
        # - date_fin_reelle renseignee OU date_fin_prevue < today -> TERMINEE
        # - date_debut <= today                                    -> EN_COURS
        # - sinon                                                  -> DECLAREE
        from datetime import date
        data = super().to_representation(instance)
        data['statut_db'] = instance.statut
        today = date.today()
        statut_db = instance.statut
        if statut_db in ('declaree', 'en_cours', 'terminee'):
            date_fin_effective = instance.date_fin_reelle or instance.date_fin_prevue
            if date_fin_effective and date_fin_effective < today:
                statut_calc = 'TERMINEE'
            elif instance.date_debut and instance.date_debut <= today:
                statut_calc = 'EN_COURS'
            else:
                statut_calc = 'DECLAREE'
        else:
            statut_calc = statut_db.upper()
        data['statut'] = statut_calc
        return data


class RappelProactifIASerializer(serializers.ModelSerializer):
    type_rappel_display = serializers.CharField(source='get_type_rappel_display', read_only=True)
    employee_nom = serializers.CharField(
        source='employee_concerne.user.nom_complet', read_only=True, default=None
    )

    class Meta:
        model = RappelProactifIA
        fields = '__all__'

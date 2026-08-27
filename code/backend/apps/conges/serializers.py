from rest_framework import serializers
from .models import LeaveType, LeaveBalance, LeaveRequest


STATUT_FRONT_MAP = {
    'en_attente': 'EN_ATTENTE_CHEF',
    'en_attente_rh': 'EN_ATTENTE_RH',
    'proposition_coulissement': 'PROPOSITION_COULISSEMENT',
    'validee': 'VALIDEE',
    'refusee': 'REJETEE',
    'en_cours': 'EN_CONGE',
    'terminee': 'TERMINEE',
    'annulee': 'ANNULEE',
}


class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = '__all__'


class LeaveBalanceSerializer(serializers.ModelSerializer):
    employee_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    matricule = serializers.CharField(source='employee.matricule', read_only=True)
    leave_type_libelle = serializers.CharField(source='leave_type.libelle', read_only=True)

    class Meta:
        model = LeaveBalance
        fields = '__all__'


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    employee_display = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    matricule = serializers.CharField(source='employee.matricule', read_only=True)
    leave_type_libelle = serializers.CharField(source='leave_type.libelle', read_only=True)
    type_conge_display = serializers.CharField(source='leave_type.libelle', read_only=True)
    nb_jours = serializers.DecimalField(
        source='jours_decomptes', max_digits=5, decimal_places=2, read_only=True
    )
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    remplacant_nom = serializers.CharField(
        source='remplacant.user.nom_complet', read_only=True, default=None
    )
    date_soumission = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = LeaveRequest
        fields = '__all__'
        read_only_fields = ('valide_par', 'date_validation', 'jours_decomptes',
                            'created_at', 'updated_at')

    def validate(self, data):
        from datetime import date
        leave_type = data.get('leave_type') or (self.instance and self.instance.leave_type)
        date_debut = data.get('date_debut') or (self.instance and self.instance.date_debut)
        date_fin = data.get('date_fin') or (self.instance and self.instance.date_fin)
        employee = data.get('employee') or (self.instance and self.instance.employee)

        # ---- Regles de coherence generales ------------------------------
        if date_debut and date_fin and date_fin < date_debut:
            raise serializers.ValidationError(
                'La date de fin ne peut pas etre anterieure a la date de debut.'
            )

        # ---- Regle specifique conge annuel -----------------------------
        if leave_type and getattr(leave_type, 'code', '') == 'ANN':
            if date_debut and date_fin:
                # Compter uniquement les jours ouvres (lundi-vendredi)
                # conformement au Code du travail camerounais.
                from datetime import timedelta as _td
                d = date_debut
                jours_ouvres = 0
                while d <= date_fin:
                    if d.weekday() < 5:  # 0=lun ... 4=ven
                        jours_ouvres += 1
                    d += _td(days=1)
                if jours_ouvres != 30:
                    raise serializers.ValidationError(
                        f"Le conge annuel ASECNA est de 30 jours ouvres "
                        f"obligatoires (du lundi au vendredi, weekends non "
                        f"decomptes). Vous avez saisi {jours_ouvres} jour(s) "
                        f"ouvre(s)."
                    )
                # Refuser un demarrage sur un weekend
                if date_debut.weekday() >= 5:
                    raise serializers.ValidationError(
                        "La date de debut du conge doit etre un jour ouvre "
                        "(lundi a vendredi)."
                    )
            if employee and date_debut:
                annee = date_debut.year
                deja_existant = LeaveRequest.objects.filter(
                    employee=employee,
                    leave_type__code='ANN',
                    statut__in=['validee', 'en_cours', 'en_attente'],
                    date_debut__year=annee,
                )
                if self.instance:
                    deja_existant = deja_existant.exclude(pk=self.instance.pk)
                if deja_existant.exists():
                    raise serializers.ValidationError(
                        f"{employee.user.nom_complet} a deja un conge annuel pour {annee}. "
                        f"Un seul conge annuel par an est autorise."
                    )

        # ---- Anti-chevauchement conge <-> conge ------------------------
        if employee and date_debut and date_fin:
            chevauchement = LeaveRequest.objects.filter(
                employee=employee,
                statut__in=['en_attente', 'en_attente_chef', 'validee', 'en_cours'],
                date_debut__lte=date_fin,
                date_fin__gte=date_debut,
            )
            if self.instance:
                chevauchement = chevauchement.exclude(pk=self.instance.pk)
            if chevauchement.exists():
                conflit = chevauchement.first()
                raise serializers.ValidationError(
                    f"Chevauchement detecte : {employee.user.nom_complet} a deja un "
                    f"conge ({conflit.get_statut_display()}) du "
                    f"{conflit.date_debut:%d/%m/%Y} au {conflit.date_fin:%d/%m/%Y}."
                )

            # ---- Anti-chevauchement conge <-> mission ------------------
            try:
                from apps.missions.models import Mission
                mission_conflit = Mission.objects.filter(
                    employee=employee,
                    statut__in=['planifiee', 'en_cours', 'validee'],
                    date_debut__lte=date_fin,
                    date_fin__gte=date_debut,
                ).first()
                if mission_conflit:
                    raise serializers.ValidationError(
                        f"Impossible : {employee.user.nom_complet} est en mission "
                        f"({mission_conflit.objet or 'mission'}) du "
                        f"{mission_conflit.date_debut:%d/%m/%Y} au "
                        f"{mission_conflit.date_fin:%d/%m/%Y}. "
                        f"On ne peut pas etre en conge et en mission en meme temps."
                    )
            except (ImportError, LookupError):
                pass

            # ---- Anti-chevauchement conge <-> maladie ------------------
            try:
                from apps.horaires.models import Maladie
                q = Maladie.objects.filter(
                    employee=employee,
                    statut__in=['declaree', 'en_cours'],
                    date_debut__lte=date_fin,
                )
                # date_fin_prevue peut etre null (arret ouvert) : on considere en cours
                maladie_conflit = q.filter(date_fin_prevue__gte=date_debut).first() \
                    or q.filter(date_fin_prevue__isnull=True).first()
                if maladie_conflit:
                    raise serializers.ValidationError(
                        f"Impossible : {employee.user.nom_complet} est en arret "
                        f"maladie depuis le {maladie_conflit.date_debut:%d/%m/%Y}. "
                        f"Traitez la reprise avant de saisir un conge."
                    )
            except (ImportError, LookupError):
                pass

        return data

    def create(self, validated_data):
        from decimal import Decimal
        date_debut = validated_data.get('date_debut')
        date_fin = validated_data.get('date_fin')
        if date_debut and date_fin:
            validated_data['jours_decomptes'] = Decimal((date_fin - date_debut).days + 1)
        return super().create(validated_data)

    def to_representation(self, instance):
        # Statut calcule dynamiquement selon les dates :
        # - validee/en_cours + date_fin < today               -> TERMINEE
        # - validee/en_cours + date_debut <= today <= date_fin -> EN_CONGE
        # - validee + date_debut > today                       -> VALIDEE (a venir)
        from datetime import date
        data = super().to_representation(instance)
        data['statut_db'] = instance.statut
        today = date.today()
        if instance.statut in ('validee', 'en_cours'):
            if instance.date_fin < today:
                statut_calc = 'TERMINEE'
            elif instance.date_debut <= today <= instance.date_fin:
                statut_calc = 'EN_CONGE'
            else:
                statut_calc = 'VALIDEE'
        else:
            statut_calc = STATUT_FRONT_MAP.get(instance.statut, instance.statut.upper())
        data['statut'] = statut_calc
        return data

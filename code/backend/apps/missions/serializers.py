from rest_framework import serializers
from .models import Mission


# Mapping statut DB -> UPPER attendu par le frontend
STATUT_MAP = {
    'brouillon': 'BROUILLON',
    'en_attente': 'EN_ATTENTE',
    'validee': 'VALIDEE',
    'refusee': 'REFUSEE',
    'en_cours': 'EN_COURS',
    'terminee': 'TERMINEE',
    'annulee': 'ANNULEE',
}


class MissionSerializer(serializers.ModelSerializer):
    # Alias attendus par le frontend
    employee_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    employee_display = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    agent_nom = serializers.CharField(source='employee.user.nom_complet', read_only=True)
    matricule = serializers.CharField(source='employee.matricule', read_only=True)
    unite_nom = serializers.CharField(source='unite.nom', read_only=True)
    objet = serializers.CharField(source='motif', required=False)
    destination = serializers.CharField(source='lieu', required=False)
    lieu_arrivee = serializers.CharField(source='lieu', required=False)
    reference = serializers.SerializerMethodField()
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = Mission
        fields = '__all__'
        read_only_fields = ('demande_par', 'unite', 'created_at', 'updated_at')
        extra_kwargs = {
            'motif': {'required': False},
            'lieu': {'required': False},
        }

    def get_reference(self, obj):
        return f"#{obj.id}"

    def validate(self, data):
        """Resout les alias frontend et complete les champs manquants."""
        # Si motif n'est pas fourni mais 'objet' l'est (via le source)
        if not data.get('motif') and self.initial_data.get('objet'):
            data['motif'] = self.initial_data['objet']
        # Si lieu n'est pas fourni mais 'destination' ou 'lieu_arrivee' l'est
        if not data.get('lieu'):
            data['lieu'] = self.initial_data.get('destination') or self.initial_data.get('lieu_arrivee') or ''

        # ---- Regles de coherence -----------------------------------------
        date_debut = data.get('date_debut') or (self.instance and self.instance.date_debut)
        date_fin = data.get('date_fin') or (self.instance and self.instance.date_fin)
        if date_debut and date_fin and date_fin < date_debut:
            raise serializers.ValidationError(
                'La date de fin ne peut pas etre anterieure a la date de debut.'
            )

        # Employee : peut venir des donnees ou de l'instance ou de initial_data
        from apps.employees.models import Employee
        employee = data.get('employee') or (self.instance and self.instance.employee)
        if not employee:
            emp_id = self.initial_data.get('employee')
            if emp_id:
                try:
                    employee = Employee.objects.get(pk=emp_id)
                except Employee.DoesNotExist:
                    employee = None

        if employee and date_debut and date_fin:
            from .models import Mission

            # ---- Anti-chevauchement mission <-> mission ------------------
            m_conflit = Mission.objects.filter(
                employee=employee,
                statut__in=['planifiee', 'en_cours', 'validee'],
                date_debut__lte=date_fin,
                date_fin__gte=date_debut,
            )
            if self.instance:
                m_conflit = m_conflit.exclude(pk=self.instance.pk)
            m_conflit = m_conflit.first()
            if m_conflit:
                raise serializers.ValidationError(
                    f"Chevauchement : {employee.user.nom_complet} a deja une mission "
                    f"du {m_conflit.date_debut:%d/%m/%Y} au {m_conflit.date_fin:%d/%m/%Y}."
                )

            # ---- Anti-chevauchement mission <-> conge --------------------
            try:
                from apps.conges.models import LeaveRequest
                c_conflit = LeaveRequest.objects.filter(
                    employee=employee,
                    statut__in=['en_attente', 'en_attente_chef', 'validee', 'en_cours'],
                    date_debut__lte=date_fin,
                    date_fin__gte=date_debut,
                ).first()
                if c_conflit:
                    raise serializers.ValidationError(
                        f"Impossible : {employee.user.nom_complet} est en conge du "
                        f"{c_conflit.date_debut:%d/%m/%Y} au {c_conflit.date_fin:%d/%m/%Y}. "
                        f"On ne peut pas etre en mission et en conge en meme temps."
                    )
            except (ImportError, LookupError):
                pass

            # ---- Anti-chevauchement mission <-> maladie ------------------
            try:
                from apps.horaires.models import Maladie
                q = Maladie.objects.filter(
                    employee=employee,
                    statut__in=['declaree', 'en_cours'],
                    date_debut__lte=date_fin,
                )
                mal = q.filter(date_fin_prevue__gte=date_debut).first() \
                    or q.filter(date_fin_prevue__isnull=True).first()
                if mal:
                    raise serializers.ValidationError(
                        f"Impossible : {employee.user.nom_complet} est en arret "
                        f"maladie depuis le {mal.date_debut:%d/%m/%Y}."
                    )
            except (ImportError, LookupError):
                pass

        return data

    def create(self, validated_data):
        """Resout employee, unite et demande_par automatiquement."""
        from apps.employees.models import Employee
        from apps.organisation.models import Unite

        request = self.context.get('request')

        # demande_par = utilisateur connecte
        if request and request.user.is_authenticated:
            validated_data['demande_par'] = request.user

        # employee : si pas fourni, prendre le premier dispo (ou raise)
        if not validated_data.get('employee'):
            emp_id = self.initial_data.get('employee')
            if emp_id:
                validated_data['employee'] = Employee.objects.get(pk=emp_id)
            else:
                raise serializers.ValidationError({'employee': "L'agent en mission est requis."})

        # unite : on prend l'unite de l'employee
        validated_data['unite'] = validated_data['employee'].unite

        return super().create(validated_data)

    def to_representation(self, instance):
        from datetime import date
        data = super().to_representation(instance)
        data['statut_db'] = instance.statut

        # Statut calcule dynamiquement selon les dates :
        # - validee + date_debut <= today <= date_fin → EN_COURS
        # - validee + today > date_fin → TERMINEE
        # - validee + date_debut > today → VALIDEE (a venir)
        today = date.today()
        if instance.statut in ('validee', 'en_cours'):
            if instance.date_fin < today:
                statut_calc = 'TERMINEE'
            elif instance.date_debut <= today <= instance.date_fin:
                statut_calc = 'EN_COURS'
            else:
                statut_calc = 'VALIDEE'
        else:
            statut_calc = STATUT_MAP.get(instance.statut, instance.statut.upper())

        data['statut'] = statut_calc
        return data

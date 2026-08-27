from rest_framework import serializers
from .models import ConflitEffectif, PropositionCoulissement


# Mapping statut DB -> UPPER attendu par le frontend
CONFLIT_STATUT_MAP = {
    'actif': 'OUVERT',
    'resolu_coulissement': 'RESOLU_COULISSEMENT',
    'resolu_refus': 'RESOLU_ANNULATION',
    'resolu_annulation': 'RESOLU_ANNULATION',
    'escalade_rh': 'EN_TRAITEMENT',
}

PROP_STATUT_MAP = {
    'en_attente': 'EN_ATTENTE',
    'acceptee': 'ACCEPTEE',
    'refusee': 'REFUSEE',
    'contre_proposition': 'EN_ATTENTE',
    'expiree': 'EXPIREE',
    'annulee_chef': 'EXPIREE',
}


class ConflitSerializer(serializers.ModelSerializer):
    # Champs attendus par le frontend
    unite_display = serializers.CharField(source='unite.nom', read_only=True)
    unite_code = serializers.CharField(source='unite.code', read_only=True)
    date_conflit = serializers.DateField(source='date_critique', read_only=True)
    effectif_disponible = serializers.IntegerField(source='effectif_prevu', read_only=True)
    effectif_minimum = serializers.IntegerField(source='seuil_minimum', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    chef_unite_nom = serializers.CharField(
        source='chef_unite.nom_complet', read_only=True, default=None
    )
    # Liste des leave_requests liées à ce conflit
    leave_requests = serializers.SerializerMethodField()

    class Meta:
        model = ConflitEffectif
        fields = '__all__'

    def get_leave_requests(self, obj):
        from apps.conges.models import LeaveRequest
        if obj.evenement_declencheur == 'leave_request':
            try:
                lr = LeaveRequest.objects.select_related('employee__user').get(pk=obj.evenement_id)
                return [{
                    'id': lr.id,
                    'employee_display': lr.employee.user.nom_complet,
                    'matricule': lr.employee.matricule,
                    'date_debut': lr.date_debut.isoformat(),
                    'date_fin': lr.date_fin.isoformat(),
                }]
            except LeaveRequest.DoesNotExist:
                return []
        return []

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['statut_db'] = instance.statut
        data['statut'] = CONFLIT_STATUT_MAP.get(instance.statut, instance.statut.upper())
        return data


class PropositionSerializer(serializers.ModelSerializer):
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    employee_display = serializers.CharField(
        source='leave_request.employee.user.nom_complet', read_only=True,
    )
    employee_nom = serializers.CharField(
        source='leave_request.employee.user.nom_complet', read_only=True,
    )
    matricule = serializers.CharField(
        source='leave_request.employee.matricule', read_only=True,
    )
    leave_request_id = serializers.IntegerField(source='leave_request.id', read_only=True)
    propose_par_nom = serializers.CharField(source='propose_par.nom_complet', read_only=True)

    class Meta:
        model = PropositionCoulissement
        fields = '__all__'
        read_only_fields = ('date_envoi', 'date_reponse', 'nombre_relances')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['statut_db'] = instance.statut
        data['statut'] = PROP_STATUT_MAP.get(instance.statut, instance.statut.upper())
        return data

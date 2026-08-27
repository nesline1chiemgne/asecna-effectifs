from rest_framework import serializers
from .models import CategoriePro, Employee


class CategorieProSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriePro
        fields = '__all__'


class EmployeeSerializer(serializers.ModelSerializer):
    # Champs derives du User : writable pour permettre l'edition depuis le frontend
    nom = serializers.CharField(source='user.nom', required=False)
    prenom = serializers.CharField(source='user.prenom', required=False)
    email = serializers.CharField(source='user.email', required=False, allow_blank=True)
    telephone = serializers.CharField(source='user.telephone', required=False, allow_blank=True)
    nom_complet = serializers.CharField(source='user.nom_complet', read_only=True)

    # Pour la creation : on accepte un code de categorie en string
    categorie_code = serializers.CharField(write_only=True, required=False, allow_blank=True)

    # FK rendus optionnels (calcule auto depuis le chef connecte)
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    unite = serializers.PrimaryKeyRelatedField(read_only=True)
    categorie = serializers.PrimaryKeyRelatedField(read_only=True)
    date_embauche = serializers.DateField(required=False, allow_null=True, input_formats=['%Y-%m-%d', 'iso-8601'])
    username = serializers.CharField(write_only=True, required=False, allow_blank=True)

    # Affichage convivial pour le frontend (lecture seule)
    unite_nom = serializers.CharField(source='unite.nom', read_only=True)
    unite_display = serializers.CharField(source='unite.nom', read_only=True)
    categorie_libelle = serializers.CharField(source='categorie.libelle', read_only=True)
    categorie_display = serializers.CharField(source='categorie.libelle', read_only=True)

    # Regime de travail lisible
    regime_travail_display = serializers.CharField(
        source='get_regime_travail_display', read_only=True
    )

    # Role de l'utilisateur (EMPLOYE / CHEF_UNITE / DRH / ADMIN)
    role = serializers.CharField(source='user.role', read_only=True)
    role_display = serializers.CharField(source='user.get_role_display', read_only=True)

    # Statut calcule a la volee (pour affichage frontend)
    statut = serializers.SerializerMethodField()
    a_un_conge_a_venir = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = '__all__'

    def get_statut(self, obj):
        """Statut consolide : ACTIF / CONGE / MISSION / INACTIF (calcule a la volee)."""
        if not obj.is_active:
            return 'INACTIF'

        from datetime import date
        today = date.today()

        # Maladie en cours ?
        try:
            from apps.horaires.models import Maladie
            if Maladie.objects.filter(
                employee=obj, statut__in=['declaree', 'en_cours'],
                date_debut__lte=today, date_fin_prevue__gte=today,
            ).exists():
                return 'MALADIE'
        except Exception:
            pass

        # Conge en cours ?
        try:
            from apps.conges.models import LeaveRequest
            if LeaveRequest.objects.filter(
                employee=obj, statut__in=['validee', 'en_cours'],
                date_debut__lte=today, date_fin__gte=today,
            ).exists():
                return 'CONGE'
        except Exception:
            pass

        # Mission en cours ?
        try:
            from apps.missions.models import Mission
            if Mission.objects.filter(
                employee=obj, statut__in=['validee', 'en_cours'],
                date_debut__lte=today, date_fin__gte=today,
            ).exists():
                return 'MISSION'
        except Exception:
            pass

        return 'ACTIF'

    def get_a_un_conge_a_venir(self, obj):
        """True si l'agent a un conge validé qui commence dans le futur."""
        from datetime import date
        try:
            from apps.conges.models import LeaveRequest
            return LeaveRequest.objects.filter(
                employee=obj,
                statut='validee',
                date_debut__gt=date.today(),
            ).exists()
        except Exception:
            return False

    def create(self, validated_data):
        """Cree un Employee + User en cascade avec valeurs par defaut intelligentes."""
        from datetime import date
        from apps.authentication.models import User
        from apps.organisation.models import Unite

        user_data = validated_data.pop('user', {})
        categorie_code = validated_data.pop('categorie_code', '') or 'BUREAU_SENIOR'
        username = validated_data.pop('username', '') or validated_data.get('matricule', '').lower().replace('-', '')

        # Resoudre la categorie
        cat, _ = CategoriePro.objects.get_or_create(
            code=categorie_code,
            defaults={'libelle': categorie_code.replace('_', ' ').title()},
        )

        # Resoudre l'unite (la premiere active disponible — celle du chef en general)
        unite = Unite.objects.filter(is_active=True).first()
        if not unite:
            raise serializers.ValidationError({'unite': "Aucune unite active disponible."})

        # Creer le User
        matricule = validated_data.get('matricule', '')
        nom = user_data.get('nom', '') or 'INCONNU'
        prenom = user_data.get('prenom', '') or 'Inconnu'
        user = User.objects.create(
            username=username,
            email=user_data.get('email', f"{username}@asecna.cm"),
            nom=nom,
            prenom=prenom,
            telephone=user_data.get('telephone', ''),
            matricule=matricule,
            role='EMPLOYE',
        )
        user.set_password('Asecna2026!')  # mot de passe par defaut
        user.save()

        # Creer l'Employee
        employee = Employee.objects.create(
            user=user,
            unite=unite,
            categorie=cat,
            matricule=matricule,
            date_embauche=validated_data.get('date_embauche') or date.today(),
            regime_travail=validated_data.get('regime_travail', 'BUREAU'),
        )
        return employee

    def update(self, instance, validated_data):
        """Met a jour l'employe + le user associe en cascade.
        Si is_active est modifie, on propage au user pour bloquer/debloquer la connexion."""
        user_data = validated_data.pop('user', {})

        # Mettre a jour le User (nom, prenom, email, telephone, is_active)
        if user_data:
            user = instance.user
            for field, value in user_data.items():
                setattr(user, field, value)
            user.save()

        # Propager is_active au user (soft delete RH)
        if 'is_active' in validated_data:
            instance.user.is_active = validated_data['is_active']
            instance.user.save()

        # Mettre a jour l'Employee
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance

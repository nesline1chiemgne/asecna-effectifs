"""
Models pour la gestion fine des horaires, absences et alertes ASECNA.

Correspond aux 5 nouvelles tables ajoutees au schema SQL :
  - quart_alternance_hebdo : suivi semaine par semaine de la regle 48h/55h
  - permission_types       : catalogue des permissions HEUREUX/MALHEUREUX
  - permission_requests    : demandes de permission deposees
  - maladies               : maladies declarees + lien conge interrompu
  - rappels_proactifs_ia   : rappels generes par l'assistant intelligent
"""
from django.conf import settings
from django.db import models


# =====================================================================
#  QUART_ALTERNANCE_HEBDO : alternance 48h / 55h pour le service quart
# =====================================================================
class QuartAlternanceHebdo(models.Model):
    """Suivi semaine par semaine de la regle 48h-55h pour un agent de quart."""

    class StatutConformite(models.TextChoices):
        CONFORME = 'conforme', 'Conforme'
        DEPASSEMENT = 'depassement', 'Depassement (>55h)'
        SOUS_VOLUME = 'sous_volume', 'Sous-volume (<48h)'
        ALTERNANCE_ROMPUE = 'alternance_rompue', 'Alternance rompue'

    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='alternances_hebdo',
    )
    annee = models.SmallIntegerField(verbose_name='Annee ISO')
    semaine_iso = models.SmallIntegerField(verbose_name='Semaine ISO (1-53)')
    date_debut_semaine = models.DateField(verbose_name='Lundi de la semaine')
    cible_heures = models.DecimalField(
        max_digits=5, decimal_places=2,
        verbose_name='Cible (48h ou 55h)',
    )
    heures_planifiees = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Heures planifiees',
    )
    heures_realisees = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Heures realisees',
    )
    statut_conformite = models.CharField(
        max_length=20,
        choices=StatutConformite.choices,
        default=StatutConformite.CONFORME,
    )
    alerte_envoyee = models.BooleanField(default=False)
    date_alerte = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'quart_alternance_hebdo'
        verbose_name = 'Suivi alternance 48h/55h'
        verbose_name_plural = 'Suivi alternance 48h/55h (hebdomadaire)'
        unique_together = (('employee', 'annee', 'semaine_iso'),)
        ordering = ['-date_debut_semaine']

    def __str__(self):
        return f"{self.employee.matricule} - S{self.semaine_iso}/{self.annee} ({self.heures_planifiees}h)"

    @property
    def ecart_cible(self):
        """Ecart entre heures planifiees et cible."""
        return self.heures_planifiees - self.cible_heures


# =====================================================================
#  PERMISSION_TYPES : catalogue HEUREUX / MALHEUREUX
# =====================================================================
class PermissionType(models.Model):
    """Type de permission d'absence (mariage, naissance, deces...)."""

    class Categorie(models.TextChoices):
        HEUREUX = 'HEUREUX', 'Evenement heureux'
        MALHEUREUX = 'MALHEUREUX', 'Evenement malheureux'

    code = models.CharField(max_length=20, unique=True)
    libelle = models.CharField(max_length=100)
    categorie = models.CharField(max_length=15, choices=Categorie.choices)
    duree_jours_max = models.DecimalField(
        max_digits=5, decimal_places=2,
        verbose_name='Duree legale maximale (jours)',
    )
    justificatif_requis = models.BooleanField(default=True)
    validation_chef = models.BooleanField(default=True)
    couleur = models.CharField(max_length=7, blank=True, help_text='Code hex pour calendrier')

    class Meta:
        db_table = 'permission_types'
        verbose_name = 'Type de permission'
        verbose_name_plural = 'Types de permission'
        ordering = ['categorie', 'code']

    def __str__(self):
        return f"{self.code} - {self.libelle}"


# =====================================================================
#  PERMISSION_REQUESTS : demandes deposees
# =====================================================================
class PermissionRequest(models.Model):
    """Demande de permission d'absence pour evenement personnel."""

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        VALIDEE = 'validee', 'Validee'
        REFUSEE = 'refusee', 'Refusee'
        ANNULEE = 'annulee', 'Annulee'

    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='permissions',
    )
    permission_type = models.ForeignKey(
        PermissionType,
        on_delete=models.PROTECT,
        related_name='requests',
    )
    date_evenement = models.DateField(help_text='Date de l evenement (mariage, deces...)')
    date_debut = models.DateField()
    date_fin = models.DateField()
    jours_decomptes = models.DecimalField(max_digits=5, decimal_places=2)
    motif = models.TextField(blank=True)
    justificatif_url = models.CharField(max_length=500, blank=True)
    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE,
    )
    motif_refus = models.TextField(blank=True)
    valide_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='permissions_validees',
    )
    date_validation = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'permission_requests'
        verbose_name = 'Demande de permission'
        verbose_name_plural = 'Demandes de permission'
        ordering = ['-date_debut']
        indexes = [
            models.Index(fields=['employee', 'date_debut', 'date_fin']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        return f"{self.employee.matricule} - {self.permission_type.code} ({self.date_debut})"


# =====================================================================
#  MALADIES : maladie + lien congé interrompu + décalage en cascade
# =====================================================================
class Maladie(models.Model):
    """Maladie declaree par le chef d'unite.

    Deux scenarios distincts :
      - Maladie pendant un conge : suspend le conge et restitue les jours
        non consommes (pas d'impact sur l'effectif present, l'agent etait
        deja absent).
      - Maladie en service : si l'absence fait passer l'effectif sous le
        seuil minimal, l'IA propose de decaler le conge prevu d'un autre
        collegue en cascade.
    """

    class Statut(models.TextChoices):
        DECLAREE = 'declaree', 'Declaree'
        EN_COURS = 'en_cours', 'En cours'
        TERMINEE = 'terminee', 'Terminee'
        ANNULEE = 'annulee', 'Annulee'

    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='maladies',
    )
    date_debut = models.DateField()
    date_fin_prevue = models.DateField(verbose_name='Date de fin annoncee')
    date_fin_reelle = models.DateField(null=True, blank=True, verbose_name='Date de reprise effective')
    duree_jours = models.DecimalField(max_digits=5, decimal_places=2)
    numero_certificat_medical = models.CharField(max_length=50, blank=True)
    medecin_emetteur = models.CharField(max_length=150, blank=True)
    certificat_url = models.CharField(max_length=500, blank=True)

    # Lien avec un conge interrompu
    leave_request_interrompu = models.ForeignKey(
        'conges.LeaveRequest',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='maladies_interruptrices',
        help_text='Conge en cours suspendu par cette maladie',
    )
    jours_conge_restitues = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        help_text='Jours rendus au solde de conge',
    )
    leave_request_decale = models.ForeignKey(
        'conges.LeaveRequest',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='maladies_creatrices_de_report',
        help_text='Conge cree pour la reprise des jours non consommes',
    )

    # Decalage en cascade
    a_provoque_decalage = models.BooleanField(
        default=False,
        help_text='TRUE si la maladie a provoque le decalage du conge d un autre collegue',
    )
    employee_decale = models.ForeignKey(
        'employees.Employee',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='conges_decales_pour_maladie',
        help_text='Collegue dont le conge a ete decale en consequence',
    )

    statut = models.CharField(
        max_length=15,
        choices=Statut.choices,
        default=Statut.DECLAREE,
    )
    declaree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='maladies_declarees',
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'maladies'
        verbose_name = 'Maladie'
        verbose_name_plural = 'Maladies'
        ordering = ['-date_debut']
        indexes = [
            models.Index(fields=['employee', 'date_debut']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        return f"{self.employee.matricule} - Maladie du {self.date_debut} ({self.duree_jours}j)"


# =====================================================================
#  RAPPELS_PROACTIFS_IA : rappels generes par l'assistant intelligent
# =====================================================================
class RappelProactifIA(models.Model):
    """Rappel proactif emis spontanement par l'assistant intelligent."""

    class TypeRappel(models.TextChoices):
        CONGE_DEMARRE = 'conge_demarre', 'Conge qui demarre'
        CONGE_SE_TERMINE = 'conge_se_termine', 'Conge qui se termine'
        MISSION_DEMARRE = 'mission_demarre', 'Mission qui demarre'
        MISSION_SE_TERMINE = 'mission_se_termine', 'Mission qui se termine'
        PERMISSION_A_VALIDER = 'permission_a_valider', 'Permission a valider'
        DEPASSEMENT_55H_IMMINENT = 'depassement_55h_imminent', 'Depassement 55h imminent'
        SOUS_48H_IMMINENT = 'sous_48h_imminent', 'Sous 48h imminent'
        ALTERNANCE_ROMPUE = 'alternance_rompue', 'Alternance 48h/55h rompue'
        SOUS_EFFECTIF_IMMINENT = 'sous_effectif_imminent', 'Sous-effectif imminent'
        CERTIFICAT_A_RECEVOIR = 'certificat_medical_a_recevoir', 'Certificat medical attendu'
        AUTRE = 'autre', 'Autre'

    class Canal(models.TextChoices):
        IN_APP = 'in_app', 'Interface web'
        EMAIL = 'email', 'Email'
        PUSH = 'push', 'Notification push'
        ALL = 'all', 'Tous canaux'

    class Statut(models.TextChoices):
        A_ENVOYER = 'a_envoyer', 'A envoyer'
        ENVOYE = 'envoye', 'Envoye'
        LU = 'lu', 'Lu par le destinataire'
        SNOOZEE = 'snoozee', 'Reporte (snooze)'
        IGNORE = 'ignore', 'Ignore'

    destinataire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rappels_recus',
        help_text="Generalement le chef d'unite",
    )
    type_rappel = models.CharField(max_length=40, choices=TypeRappel.choices)
    titre = models.CharField(max_length=255)
    message = models.TextField()
    employee_concerne = models.ForeignKey(
        'employees.Employee',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='rappels_associes',
    )
    entite_source_type = models.CharField(max_length=50, blank=True)
    entite_source_id = models.BigIntegerField(null=True, blank=True)
    date_evenement = models.DateTimeField(help_text='Date a laquelle le rappel se rapporte')
    declenche_par_ia = models.BooleanField(default=True)
    statut = models.CharField(
        max_length=15,
        choices=Statut.choices,
        default=Statut.A_ENVOYER,
    )
    envoye_at = models.DateTimeField(null=True, blank=True)
    lu_at = models.DateTimeField(null=True, blank=True)
    canal = models.CharField(
        max_length=10,
        choices=Canal.choices,
        default=Canal.IN_APP,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'rappels_proactifs_ia'
        verbose_name = 'Rappel proactif IA'
        verbose_name_plural = 'Rappels proactifs IA'
        ordering = ['-date_evenement']
        indexes = [
            models.Index(fields=['destinataire', 'statut']),
            models.Index(fields=['type_rappel']),
            models.Index(fields=['statut', 'date_evenement']),
        ]

    def __str__(self):
        return f"[{self.type_rappel}] {self.titre[:60]}"

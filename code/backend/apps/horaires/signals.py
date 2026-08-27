"""
Signaux Django : notifie automatiquement le chef d'unite de TOUS les
evenements importants (congés, permissions, maladies, missions, conflits,
violations 48h/55h).

Tout passe par 2 canaux :
  1. apps.notifications.models.Notification (cloche en haut a droite)
  2. apps.horaires.models.RappelProactifIA (rappels IA proactifs)
"""
from datetime import date as date_cls
from django.conf import settings
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone

from .models import QuartAlternanceHebdo, RappelProactifIA, Maladie, PermissionRequest


# ===================================================================
#  Helpers communs
# ===================================================================
def _get_chef_unite(employee_or_unite=None):
    """Retrouve le chef d'unite (FK chef_unite d'une unite ou superuser)."""
    try:
        if employee_or_unite is None:
            from apps.organisation.models import Unite
            unite = Unite.objects.filter(is_active=True).first()
            return unite.chef_unite if unite else None
        if hasattr(employee_or_unite, 'unite'):
            return employee_or_unite.unite.chef_unite
        if hasattr(employee_or_unite, 'chef_unite'):
            return employee_or_unite.chef_unite
    except Exception:
        pass
    # Fallback : un superuser
    from apps.authentication.models import User
    return User.objects.filter(is_superuser=True).first()


def _notifier(chef, titre, contenu, type_notif='ALERTE', metadata=None):
    """Cree une notification + rappel IA."""
    if not chef:
        return
    try:
        from apps.notifications.models import Notification
        Notification.objects.create(
            user=chef,
            type_notification=type_notif,
            titre=titre,
            contenu=contenu,
            lue=False,
            metadata=metadata or {},
        )
    except Exception:
        pass


def _creer_rappel_ia(chef, type_rappel, titre, message, employee=None,
                     source_type='', source_id=None):
    """Cree un rappel proactif IA (visible dans le chatbot et l'admin)."""
    if not chef:
        return
    # Anti-doublon
    if source_type and source_id is not None:
        exists = RappelProactifIA.objects.filter(
            destinataire=chef,
            entite_source_type=source_type,
            entite_source_id=source_id,
            statut__in=['a_envoyer', 'envoye'],
        ).exists()
        if exists:
            return
    try:
        RappelProactifIA.objects.create(
            destinataire=chef,
            type_rappel=type_rappel,
            titre=titre,
            message=message,
            employee_concerne=employee,
            entite_source_type=source_type,
            entite_source_id=source_id,
            date_evenement=timezone.now(),
            declenche_par_ia=True,
            canal='in_app',
            statut='a_envoyer',
        )
    except Exception:
        pass


# ===================================================================
#  1. Violation 48h/55h
# ===================================================================
@receiver(post_save, sender=QuartAlternanceHebdo)
def alerter_violation_alternance(sender, instance, created, **kwargs):
    heures = float(instance.heures_planifiees)
    cible = float(instance.cible_heures)
    nom = instance.employee.user.nom_complet
    semaine_iso = f"S{instance.semaine_iso}/{instance.annee}"

    type_rappel, titre, message = None, "", ""
    if heures > 55:
        type_rappel = 'depassement_55h_imminent'
        titre = f"⚠️ Dépassement 55h : {nom}"
        message = (f"{nom} (matricule {instance.employee.matricule}) est planifié à {heures}h "
                   f"pour {semaine_iso}, ce qui dépasse le plafond légal de 55h. "
                   f"Action requise : réduire la charge horaire.")
    elif heures < 48:
        type_rappel = 'sous_48h_imminent'
        titre = f"⚠️ Sous 48h : {nom}"
        message = (f"{nom} est planifié à seulement {heures}h pour {semaine_iso}, "
                   f"ce qui est sous le plancher légal de 48h. "
                   f"Action requise : augmenter la charge horaire.")
    elif instance.statut_conformite == 'alternance_rompue':
        type_rappel = 'alternance_rompue'
        titre = f"⚠️ Alternance rompue : {nom}"
        message = (f"{nom} ne respecte plus l'alternance 48h/55h pour {semaine_iso}. "
                   f"Le Code du travail impose cette alternance.")

    if type_rappel:
        chef = _get_chef_unite(instance.employee)
        _notifier(chef, titre, message, type_notif='VIOLATION_HORAIRE')
        _creer_rappel_ia(chef, type_rappel, titre, message, instance.employee,
                         source_type='quart_alternance_hebdo', source_id=instance.id)
        if not instance.alerte_envoyee:
            QuartAlternanceHebdo.objects.filter(id=instance.id).update(
                alerte_envoyee=True, date_alerte=timezone.now()
            )


# ===================================================================
#  2. Demande de congé déposée
# ===================================================================
@receiver(post_save)
def alerter_demande_conge(sender, instance, created, **kwargs):
    if sender.__name__ != 'LeaveRequest':
        return
    if not created:
        return
    nom = instance.employee.user.nom_complet
    titre = f"📋 Nouvelle demande de congé : {nom}"
    message = (f"{nom} ({instance.employee.matricule}) a déposé une demande de congé "
               f"du {instance.date_debut.strftime('%d/%m/%Y')} au "
               f"{instance.date_fin.strftime('%d/%m/%Y')} "
               f"({instance.jours_decomptes} jours). Action requise : valider ou refuser.")
    chef = _get_chef_unite(instance.employee)
    _notifier(chef, titre, message, type_notif='CONGE_NOUVEAU')
    _creer_rappel_ia(chef, 'permission_a_valider', titre, message, instance.employee,
                     source_type='leave_request', source_id=instance.id)


# ===================================================================
#  3. Demande de permission déposée
# ===================================================================
@receiver(post_save, sender=PermissionRequest)
def alerter_demande_permission(sender, instance, created, **kwargs):
    if not created:
        return
    nom = instance.employee.user.nom_complet
    type_p = instance.permission_type.libelle
    categorie = "événement heureux" if instance.permission_type.categorie == 'HEUREUX' else "événement malheureux"
    titre = f"📋 Permission demandée : {nom} ({type_p})"
    message = (f"{nom} sollicite une permission pour {type_p} ({categorie}) "
               f"du {instance.date_debut.strftime('%d/%m/%Y')} au "
               f"{instance.date_fin.strftime('%d/%m/%Y')} "
               f"({instance.jours_decomptes} jours). Action requise : valider.")
    chef = _get_chef_unite(instance.employee)
    _notifier(chef, titre, message, type_notif='PERMISSION_NOUVELLE')
    _creer_rappel_ia(chef, 'permission_a_valider', titre, message, instance.employee,
                     source_type='permission_request', source_id=instance.id)


# ===================================================================
#  4. Maladie déclarée
# ===================================================================
@receiver(post_save, sender=Maladie)
def alerter_maladie(sender, instance, created, **kwargs):
    if not created:
        return
    nom = instance.employee.user.nom_complet
    titre = f"🩺 Maladie déclarée : {nom}"
    message = (f"{nom} ({instance.employee.matricule}) est en arrêt maladie "
               f"du {instance.date_debut.strftime('%d/%m/%Y')} au "
               f"{instance.date_fin_prevue.strftime('%d/%m/%Y')} "
               f"({instance.duree_jours} jours).")
    if instance.leave_request_interrompu_id:
        message += " Son congé en cours est automatiquement suspendu et les jours sont restitués au solde."
    if instance.a_provoque_decalage:
        message += " ATTENTION : cette maladie a provoqué le décalage du congé d'un autre agent."
    chef = _get_chef_unite(instance.employee)
    _notifier(chef, titre, message, type_notif='MALADIE_DECLAREE')
    _creer_rappel_ia(chef, 'certificat_medical_a_recevoir', titre, message, instance.employee,
                     source_type='maladie', source_id=instance.id)


# ===================================================================
#  5. Mission demandée / créée
# ===================================================================
@receiver(post_save)
def alerter_nouvelle_mission(sender, instance, created, **kwargs):
    if sender.__name__ != 'Mission':
        return
    if not created:
        return
    nom = instance.employee.user.nom_complet
    titre = f"✈️ Mission programmée : {nom} → {instance.lieu}"
    message = (f"Mission '{instance.motif}' planifiée pour {nom} à {instance.lieu} "
               f"du {instance.date_debut.strftime('%d/%m/%Y')} au "
               f"{instance.date_fin.strftime('%d/%m/%Y')}. "
               f"Vérifiez l'impact sur l'effectif de l'unité.")
    chef = _get_chef_unite(instance.employee)
    _notifier(chef, titre, message, type_notif='MISSION_NOUVELLE')
    _creer_rappel_ia(chef, 'mission_demarre', titre, message, instance.employee,
                     source_type='mission', source_id=instance.id)


# ===================================================================
#  6. Conflit d'effectif détecté
# ===================================================================
@receiver(post_save)
def alerter_conflit_effectif(sender, instance, created, **kwargs):
    if sender.__name__ != 'ConflitEffectif':
        return
    if not created:
        return
    titre = f"🚨 Conflit d'effectif détecté"
    message = (f"À la date du {instance.date_critique.strftime('%d/%m/%Y')}, "
               f"l'effectif prévu ({instance.effectif_prevu} personnes) "
               f"passe sous le seuil minimum ({instance.seuil_minimum}). "
               f"Action requise : proposer un coulissement ou refuser une absence.")
    chef = _get_chef_unite()
    _notifier(chef, titre, message, type_notif='CONFLIT_EFFECTIF')
    _creer_rappel_ia(chef, 'sous_effectif_imminent', titre, message,
                     source_type='conflit_effectif', source_id=instance.id)


# ===================================================================
#  7. Proposition de coulissement créée
# ===================================================================
@receiver(post_save)
def alerter_proposition_coulissement(sender, instance, created, **kwargs):
    if sender.__name__ != 'PropositionCoulissement':
        return
    if not created:
        return
    try:
        nom = instance.leave_request.employee.user.nom_complet
    except Exception:
        nom = "un agent"
    titre = f"💡 Proposition de coulissement : {nom}"
    message = (f"Une proposition de décalage du congé de {nom} de {instance.decalage_jours} jours "
               f"a été créée. En attente de l'accord de l'agent concerné.")
    chef = _get_chef_unite()
    _notifier(chef, titre, message, type_notif='COULISSEMENT_PROPOSE')


# ===================================================================
#  8. ALERTE ERREUR DU CHEF — pre_save sur LeaveRequest
#     Detecte avant enregistrement si la validation creerait un probleme
# ===================================================================
def _effectif_disponible_a_date(unite, date_critique, exclure_leave_request_id=None):
    """Calcule l'effectif present a une date donnee."""
    from apps.employees.models import Employee
    from apps.conges.models import LeaveRequest
    from apps.missions.models import Mission

    total = Employee.objects.filter(unite=unite, is_active=True).count()

    leaves = LeaveRequest.objects.filter(
        employee__unite=unite,
        statut__in=['validee', 'en_cours'],
        date_debut__lte=date_critique,
        date_fin__gte=date_critique,
    )
    if exclure_leave_request_id:
        leaves = leaves.exclude(id=exclure_leave_request_id)
    en_conge = leaves.count()

    en_mission = Mission.objects.filter(
        employee__unite=unite,
        statut__in=['en_cours', 'validee'],
        date_debut__lte=date_critique,
        date_fin__gte=date_critique,
    ).count()

    en_maladie = Maladie.objects.filter(
        employee__unite=unite,
        statut__in=['declaree', 'en_cours'],
        date_debut__lte=date_critique,
        date_fin_prevue__gte=date_critique,
    ).count()

    return total - en_conge - en_mission - en_maladie


@receiver(pre_save)
def detecter_erreur_validation_conge(sender, instance, **kwargs):
    """
    Si le chef tente de VALIDER un conge qui creerait un sous-effectif
    ou un depassement du quota annuel, alerter avant que ca passe.
    """
    if sender.__name__ != 'LeaveRequest':
        return

    # Recuperer l ancien statut
    try:
        ancien = sender.objects.get(pk=instance.pk)
        ancien_statut = ancien.statut
    except sender.DoesNotExist:
        return  # creation, pas une validation

    # Detecte un passage de en_attente vers validee
    if ancien_statut == instance.statut:
        return
    if instance.statut != 'validee':
        return

    nom = instance.employee.user.nom_complet
    unite = instance.employee.unite
    seuil_min = getattr(unite, 'effectif_minimum', 3)

    # Test : a la date de debut, l effectif present est-il sous le seuil ?
    effectif_jour_J = _effectif_disponible_a_date(
        unite, instance.date_debut, exclure_leave_request_id=instance.id
    )
    # On retire 1 (l agent concerne par le conge qu on valide)
    effectif_apres_validation = effectif_jour_J - 1

    chef = _get_chef_unite(instance.employee)

    if effectif_apres_validation < seuil_min:
        titre = f"🛑 ATTENTION — Validation refusée par le système"
        message = (
            f"Vous tentez de valider le congé de {nom} du "
            f"{instance.date_debut.strftime('%d/%m/%Y')} au "
            f"{instance.date_fin.strftime('%d/%m/%Y')}, mais cela ferait passer "
            f"l'effectif présent à {effectif_apres_validation} personnes, "
            f"sous le seuil minimum de {seuil_min}. "
            f"Suggestion : proposez un coulissement à l'agent ou refusez."
        )
        _notifier(chef, titre, message, type_notif='ERREUR_CHEF_SOUS_EFFECTIF')
        _creer_rappel_ia(chef, 'sous_effectif_imminent', titre, message, instance.employee,
                         source_type='leave_request', source_id=instance.id)

    # Test : verifier le quota annuel (30 jours/an)
    from apps.conges.models import LeaveRequest
    annee = instance.date_debut.year
    deja_pris = LeaveRequest.objects.filter(
        employee=instance.employee,
        date_debut__year=annee,
        statut__in=['validee', 'en_cours', 'terminee'],
    ).exclude(id=instance.id).values_list('jours_decomptes', flat=True)
    total_pris = float(sum(deja_pris)) + float(instance.jours_decomptes)

    if total_pris > 30:
        titre = f"🛑 ATTENTION — Quota annuel dépassé"
        message = (
            f"Si vous validez ce congé, {nom} aura pris {total_pris} jours en {annee}, "
            f"ce qui dépasse le quota annuel de 30 jours fixé par le Code du travail. "
            f"Suggestion : refuser, ou proposer un report sur l'année suivante."
        )
        _notifier(chef, titre, message, type_notif='ERREUR_CHEF_QUOTA')
        _creer_rappel_ia(chef, 'autre', titre, message, instance.employee,
                         source_type='leave_request', source_id=instance.id)


# ===================================================================
#  9. ALERTE ERREUR DU CHEF — affectation horaire excessive
# ===================================================================
@receiver(pre_save, sender=QuartAlternanceHebdo)
def detecter_erreur_affectation_quart(sender, instance, **kwargs):
    """
    Si le chef saisit une affectation qui viole la regle 48h/55h
    OU qui rompt l alternance avec la semaine precedente, alerter.
    """
    heures = float(instance.heures_planifiees or 0)
    nom = instance.employee.user.nom_complet
    chef = _get_chef_unite(instance.employee)

    if heures > 60:
        titre = "🛑 Affectation horaire IMPOSSIBLE"
        message = (
            f"Vous tentez d'affecter {nom} à {heures}h sur une semaine, "
            f"ce qui est largement au-dessus du plafond légal de 55h. "
            f"Le Code du travail camerounais l'interdit. Action requise : "
            f"réduire à 55h maximum."
        )
        _notifier(chef, titre, message, type_notif='ERREUR_CHEF_HORAIRES')

    # Verifier l alternance avec la semaine precedente
    if heures in (48.0, 55.0):
        from datetime import timedelta
        lundi_precedent = instance.date_debut_semaine - timedelta(days=7)
        semaine_prec = QuartAlternanceHebdo.objects.filter(
            employee=instance.employee,
            date_debut_semaine=lundi_precedent,
        ).first()
        if semaine_prec and float(semaine_prec.heures_planifiees) == heures:
            titre = "⚠️ Alternance 48h/55h rompue"
            message = (
                f"Vous affectez {nom} à {heures}h alors que la semaine précédente "
                f"était déjà à {heures}h. L'alternance impose 48h ↔ 55h "
                f"d'une semaine sur l'autre. Suggestion : passer à "
                f"{'48h' if heures == 55 else '55h'} cette semaine."
            )
            _notifier(chef, titre, message, type_notif='ERREUR_CHEF_ALTERNANCE')

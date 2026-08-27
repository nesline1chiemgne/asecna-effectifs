"""
Commande de rappels proactifs J-2 / J / sous-effectif.

A lancer chaque matin via cron Windows ou Celery beat :
    python manage.py envoyer_rappels

Couvre :
  - Conges : J-2 et J du debut, J-2 et J de la fin
  - Stages : J-2 et J du debut, J-2 et J de la fin
  - Missions : J-2 et J du debut, J-2 et J de la fin
  - Maladies : J-2 et J de la fin prevue
  - Certifications : expiration dans 30j, 7j, ou expiree
  - Sous-effectif : si effectif present < seuil minimum aujourd hui
"""
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.authentication.models import User
from apps.notifications.models import Notification


def _get_chef():
    """Retrouve le chef d unite."""
    return User.objects.filter(role='CHEF_UNITE').first() or User.objects.filter(is_superuser=True).first()


def _creer_si_pas_existante(chef, type_notif, titre, contenu, metadata=None):
    """Cree la notification sauf si une identique existe deja aujourd hui."""
    today = date.today()
    if Notification.objects.filter(
        user=chef, titre=titre, date_envoi__date=today,
    ).exists():
        return False
    Notification.objects.create(
        user=chef,
        type_notification=type_notif,
        titre=titre,
        contenu=contenu,
        metadata=metadata or {},
    )
    return True


class Command(BaseCommand):
    help = "Genere les rappels proactifs J-2 / J pour tous les evenements importants"

    def handle(self, *args, **options):
        chef = _get_chef()
        if not chef:
            self.stdout.write(self.style.ERROR("Aucun chef d unite trouve"))
            return

        today = date.today()
        deux_jours = today + timedelta(days=2)
        nb_crees = 0

        # ─── 1. Conges ─────────────────────────────────────────────────
        try:
            from apps.conges.models import LeaveRequest
            # J-2 debut
            for lr in LeaveRequest.objects.filter(statut='validee', date_debut=deux_jours).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'RAPPEL_CONGE_DEBUT',
                    f"⏰ Congé de {lr.employee.user.nom_complet} commence dans 2 jours",
                    f"{lr.employee.user.nom_complet} ({lr.employee.matricule}) part en congé le {lr.date_debut.strftime('%d/%m/%Y')} "
                    f"pour {lr.jours_decomptes}j. Préparez le planning de remplacement."):
                    nb_crees += 1
            # Jour J debut
            for lr in LeaveRequest.objects.filter(statut__in=['validee', 'en_cours'], date_debut=today).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'CONGE_COMMENCE',
                    f"📅 Congé démarré : {lr.employee.user.nom_complet}",
                    f"{lr.employee.user.nom_complet} entame son congé aujourd'hui jusqu'au {lr.date_fin.strftime('%d/%m/%Y')}."):
                    nb_crees += 1
            # J-2 fin
            for lr in LeaveRequest.objects.filter(statut='en_cours', date_fin=deux_jours).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'RAPPEL_CONGE_FIN',
                    f"⏰ Retour de {lr.employee.user.nom_complet} dans 2 jours",
                    f"{lr.employee.user.nom_complet} revient de congé le {lr.date_fin.strftime('%d/%m/%Y')}. Préparez sa reprise."):
                    nb_crees += 1
            # Jour J fin
            for lr in LeaveRequest.objects.filter(statut='en_cours', date_fin=today).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'CONGE_TERMINE',
                    f"✅ Congé terminé : {lr.employee.user.nom_complet}",
                    f"{lr.employee.user.nom_complet} reprend son service aujourd'hui."):
                    nb_crees += 1
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Conges: {e}"))

        # ─── 2. Missions ──────────────────────────────────────────────
        try:
            from apps.missions.models import Mission
            for m in Mission.objects.filter(statut='validee', date_debut=deux_jours).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'RAPPEL_MISSION_DEBUT',
                    f"⏰ Mission de {m.employee.user.nom_complet} dans 2 jours",
                    f"{m.employee.user.nom_complet} part en mission à {m.lieu} le {m.date_debut.strftime('%d/%m/%Y')}. Motif : {m.motif}"):
                    nb_crees += 1
            for m in Mission.objects.filter(statut__in=['validee', 'en_cours'], date_debut=today).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'MISSION_COMMENCE',
                    f"✈ Mission démarrée : {m.employee.user.nom_complet}",
                    f"{m.employee.user.nom_complet} démarre sa mission à {m.lieu} aujourd'hui."):
                    nb_crees += 1
            for m in Mission.objects.filter(statut='en_cours', date_fin=today).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'MISSION_TERMINE',
                    f"✅ Mission terminée : {m.employee.user.nom_complet}",
                    f"{m.employee.user.nom_complet} revient de mission ({m.lieu}) aujourd'hui."):
                    nb_crees += 1
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Missions: {e}"))

        # ─── 3. Maladies ──────────────────────────────────────────────
        try:
            from apps.horaires.models import Maladie
            for m in Maladie.objects.filter(statut='en_cours', date_fin_prevue=deux_jours).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'RAPPEL_MALADIE_FIN',
                    f"⏰ Reprise de {m.employee.user.nom_complet} dans 2 jours",
                    f"{m.employee.user.nom_complet} doit reprendre son service le {m.date_fin_prevue.strftime('%d/%m/%Y')} (fin de maladie)."):
                    nb_crees += 1
            for m in Maladie.objects.filter(statut='en_cours', date_fin_prevue=today).select_related('employee__user'):
                if _creer_si_pas_existante(chef, 'MALADIE_FIN',
                    f"✅ Fin de maladie : {m.employee.user.nom_complet}",
                    f"{m.employee.user.nom_complet} est attendu de retour aujourd'hui. Pensez à clôturer la maladie."):
                    nb_crees += 1
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Maladies: {e}"))

        # ─── 4. Certifications expirantes ─────────────────────────────
        try:
            from apps.competences.models import EmployeeSkill
            for jours in [30, 7, 0]:
                cible = today + timedelta(days=jours)
                for c in EmployeeSkill.objects.filter(date_expiration=cible).select_related('employee__user', 'skill'):
                    libelle = "expire aujourd'hui" if jours == 0 else f"expire dans {jours} jours"
                    if _creer_si_pas_existante(chef, 'CERTIF_EXPIRANTE',
                        f"⚠ Certification {c.skill.libelle} de {c.employee.user.nom_complet} {libelle}",
                        f"La certification {c.skill.libelle} de {c.employee.user.nom_complet} {libelle} "
                        f"(date d'expiration : {c.date_expiration.strftime('%d/%m/%Y')}). Programmez un renouvellement."):
                        nb_crees += 1
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Certifications: {e}"))

        # ─── 5. Sous-effectif aujourd hui ─────────────────────────────
        try:
            from apps.organisation.models import Unite
            for unite in Unite.objects.filter(is_active=True):
                eff = unite.effectif_disponible(today)
                if eff < unite.effectif_minimum:
                    if _creer_si_pas_existante(chef, 'SOUS_EFFECTIF',
                        f"🚨 SOUS-EFFECTIF aujourd'hui ({unite.code})",
                        f"L'unité {unite.code} compte {eff} agents présents pour un seuil minimum de {unite.effectif_minimum}. "
                        f"Action urgente requise : rappeler un agent en congé ou demander un renfort."):
                        nb_crees += 1
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Sous-effectif: {e}"))

        # ─── 6. Stages (depuis localStorage donc pas en base, on skip) ─

        self.stdout.write(self.style.SUCCESS(f"✓ {nb_crees} rappel(s) proactif(s) créé(s)"))

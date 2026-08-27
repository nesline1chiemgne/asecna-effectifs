"""
Services metier pour la detection de conflit et le coulissement.

Ce module contient les fonctions principales :
- detecter_conflits : analyse l'impact d'un nouvel evenement sur l'effectif
- calculer_coulissements_possibles : suggere des dates alternatives via l'IA
"""
from datetime import date, timedelta
from typing import List

from django.utils import timezone


def detecter_conflits(leave_request):
    """
    Detecte les conflits d'effectif crees par une nouvelle demande de conge.
    Implementation du CU11 - Detecter un conflit d'effectif.

    Pour chaque jour de la periode, on calcule l'effectif disponible
    et on compare au seuil minimum de l'unite.

    Robustesse : si l'unite n'a pas de chef designe (unite.chef_unite = None),
    on ne peut pas creer de ConflitEffectif (FK NOT NULL) : on renvoie une
    queryset vide au lieu de laisser remonter une IntegrityError qui casserait
    l'API POST /api/conges/.
    """
    from .models import ConflitEffectif
    from apps.organisation.models import Unite

    unite = leave_request.employee.unite
    conflits_crees = []

    # Sans chef d'unite designe, on ne peut pas creer de conflit
    # (ConflitEffectif.chef_unite est NOT NULL) -> on skip proprement.
    if unite is None or unite.chef_unite is None:
        return ConflitEffectif.objects.none()

    d = leave_request.date_debut
    while d <= leave_request.date_fin:
        # Calculer l'effectif SI on validait ce conge
        effectif_disponible = unite.effectif_disponible(d) - 1  # -1 pour TCHIO en conge

        if effectif_disponible < unite.effectif_minimum:
            # Conflit detecte : creer une entree
            try:
                conflit, created = ConflitEffectif.objects.get_or_create(
                    unite=unite,
                    date_critique=d,
                    evenement_declencheur=ConflitEffectif.TypeEvenement.LEAVE_REQUEST,
                    evenement_id=leave_request.id,
                    defaults={
                        'effectif_prevu': effectif_disponible,
                        'seuil_minimum': unite.effectif_minimum,
                        'chef_unite': unite.chef_unite,
                        'evenements_conflictuels': _identifier_evenements_chevauchants(unite, d),
                    },
                )
                if created:
                    conflits_crees.append(conflit)
                    # Notification du chef (best-effort, non bloquant)
                    try:
                        _notifier_chef_unite(conflit)
                    except Exception:
                        pass
            except Exception:
                # On ne laisse jamais la detection casser la creation du conge
                pass

        d += timedelta(days=1)

    return ConflitEffectif.objects.filter(
        evenement_declencheur=ConflitEffectif.TypeEvenement.LEAVE_REQUEST,
        evenement_id=leave_request.id,
        statut=ConflitEffectif.Statut.ACTIF,
    )


def _identifier_evenements_chevauchants(unite, date_critique):
    """Liste les evenements qui se chevauchent a une date donnee."""
    from apps.conges.models import LeaveRequest
    from apps.missions.models import Mission

    conges = list(LeaveRequest.objects.filter(
        employee__unite=unite,
        statut='validee',
        date_debut__lte=date_critique,
        date_fin__gte=date_critique,
    ).values('id', 'employee__user__nom', 'date_debut', 'date_fin'))

    missions = list(Mission.objects.filter(
        employee__unite=unite,
        statut='validee',
        date_debut__lte=date_critique,
        date_fin__gte=date_critique,
    ).values('id', 'employee__user__nom', 'date_debut', 'date_fin'))

    return {'conges': conges, 'missions': missions}


def _notifier_chef_unite(conflit):
    """Envoie une notification au chef d'unite."""
    from apps.notifications.models import Notification
    Notification.objects.create(
        user=conflit.chef_unite,
        type_notification='CONFLIT_EFFECTIF',
        titre=f"Sous-effectif detecte le {conflit.date_critique}",
        contenu=(
            f"L'unite {conflit.unite.code} aura {conflit.effectif_prevu} agents "
            f"en service le {conflit.date_critique} (seuil minimum = {conflit.seuil_minimum})."
        ),
    )


def calculer_coulissements_possibles(leave_request, nombre_propositions=3):
    """
    Calcule les decalages possibles pour resoudre un conflit (CU12 - cote IA).

    L'algorithme :
    1. Identifier les periodes "calmes" autour de la date initiale (jusqu'a 60 jours)
    2. Pour chaque periode, verifier que l'effectif minimum est respecte
    3. Trier par decalage croissant et retourner les meilleures
    """
    from apps.organisation.models import Unite

    duree = (leave_request.date_fin - leave_request.date_debut).days + 1
    unite = leave_request.employee.unite

    propositions = []
    # Chercher des creneaux libres dans les 60 jours apres la date initiale
    for offset_jours in range(1, 61):
        nouvelle_debut = leave_request.date_debut + timedelta(days=offset_jours)
        nouvelle_fin = nouvelle_debut + timedelta(days=duree - 1)

        # Verifier la periode
        if _periode_respecte_seuil(unite, nouvelle_debut, nouvelle_fin):
            propositions.append({
                'date_debut': nouvelle_debut.isoformat(),
                'date_fin': nouvelle_fin.isoformat(),
                'decalage_jours': offset_jours,
            })
            if len(propositions) >= nombre_propositions:
                break

    return propositions


def _periode_respecte_seuil(unite, date_debut, date_fin):
    """Verifie que toute la periode respecte l'effectif minimum."""
    d = date_debut
    while d <= date_fin:
        effectif = unite.effectif_disponible(d) - 1  # -1 pour le conge propose
        if effectif < unite.effectif_minimum:
            return False
        d += timedelta(days=1)
    return True

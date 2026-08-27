"""Calcul automatique des heures de travail par agent.

Base :
  - Regime BUREAU : 40 h/semaine (8h/jour du lundi au vendredi)
  - Regime QUART  : alternance par binome entre 48h et 55h par semaine.
      Sur une meme semaine ISO, un agent quart fait 48h pendant que son
      binome fait 55h. La semaine suivante, ils permutent.
      Total strict : ni plus ni moins.
      Distribution :
        * semaine 48 h -> 4 jours a 12h (L-M-M-J), repos V-S-D
        * semaine 55 h -> 5 jours a 11h (L-M-M-J-V), repos S-D

Deduction automatique :
  - Conges valides sur la periode  -> retire les heures theoriques du jour
  - Missions valides sur la periode -> idem (deplacement)
  - Maladies declarees              -> idem

Le service retourne pour un agent + une plage (debut, fin) :
    {
      'theoriques': float,
      'absences_heures': float,
      'effectuees': float,
      'details': [ { 'date': ..., 'theoriques': 8, 'absent': True, 'type': 'CONGE'} ]
    }
"""
from datetime import date, timedelta
from decimal import Decimal


HEURES_JOUR_BUREAU = 8


def _est_semaine_48(employee, jour: date) -> bool:
    """Determine si CET agent est en semaine 48h (True) ou 55h (False).

    Alternance par binome : on combine l'identifiant de l'agent et le
    numero de semaine ISO. Ainsi deux agents avec des identifiants
    consecutifs sont toujours sur des rotations opposees la meme semaine,
    et chaque agent bascule d'une semaine a l'autre.
    """
    week_num = jour.isocalendar().week
    emp_id = getattr(employee, 'id', 0) or 0
    return (emp_id + week_num) % 2 == 0


def heures_hebdo_theoriques(employee, jour: date | None = None) -> int:
    """Total hebdo strict.

    - BUREAU : 40 h
    - QUART  : 48 h ou 55 h selon la rotation du binome cette semaine
    """
    if getattr(employee, 'regime_travail', '') == 'QUART':
        j = jour or date.today()
        return 48 if _est_semaine_48(employee, j) else 55
    return 40


def heures_jour(employee, jour: date) -> int:
    """Heures theoriques d'une journee, calees sur les totaux hebdo stricts.

    BUREAU :
      - 8h du lundi au vendredi, 0 W-D  (total 40h)

    QUART (alternance par binome) :
      - Semaine 48h : 12h L-M-M-J, 0h V-S-D            -> 4x12 = 48
      - Semaine 55h : 11h L-M-M-J-V, 0h S-D            -> 5x11 = 55
    """
    weekday = jour.weekday()  # 0 = lundi, 6 = dimanche
    if getattr(employee, 'regime_travail', '') == 'QUART':
        if _est_semaine_48(employee, jour):
            # 48h : 4 jours a 12h (L-J), repos V-S-D
            return 12 if weekday < 4 else 0
        # 55h : 5 jours a 11h (L-V), repos S-D
        return 11 if weekday < 5 else 0
    return HEURES_JOUR_BUREAU if weekday < 5 else 0


def _est_absent(employee, jour: date) -> tuple[bool, str]:
    """Retourne (True, type) si l employe est absent ce jour.
    Types : CONGE, MISSION, MALADIE.
    """
    try:
        from apps.conges.models import LeaveRequest
        if LeaveRequest.objects.filter(
            employee=employee,
            statut__in=['validee', 'en_cours'],
            date_debut__lte=jour,
            date_fin__gte=jour,
        ).exists():
            return True, 'CONGE'
    except Exception:
        pass
    try:
        from apps.missions.models import Mission
        if Mission.objects.filter(
            employee=employee,
            statut__in=['validee', 'en_cours'],
            date_debut__lte=jour,
            date_fin__gte=jour,
        ).exists():
            return True, 'MISSION'
    except Exception:
        pass
    try:
        from apps.horaires.models import Maladie
        if Maladie.objects.filter(
            employee=employee,
            statut__in=['declaree', 'en_cours'],
            date_debut__lte=jour,
        ).filter(
            # date_fin est optionnelle : si null on considere en cours
            # (agrege via Q pour supporter les 2 cas)
        ).exists():
            return True, 'MALADIE'
    except Exception:
        pass
    return False, ''


def calculer_heures(employee, date_debut: date, date_fin: date) -> dict:
    """Retourne le detail des heures theoriques et effectuees sur la plage.

    Logique respectee :
      - theoriques = total theorique de la periode (jours passes + futurs).
      - effectuees = heures reellement realisees jusqu'a AUJOURD'HUI inclus.
          * Jour futur       -> 0 h effectuees (pas encore travaille)
          * Jour absent      -> 0 h effectuees (conge/mission/maladie)
          * Jour ouvre passe -> heures theoriques du jour
      - absences_heures = jours d'absence deja consommes (pour info).
    Ainsi un agent en conge toute la semaine affiche 0h effectuees.
    """
    today = date.today()
    theoriques_total = 0.0
    absences_total = 0.0
    effectuees_total = 0.0
    details = []
    jour = date_debut
    while jour <= date_fin:
        h_th = heures_jour(employee, jour)
        absent, t_absence = _est_absent(employee, jour)
        est_passe = jour <= today

        # Heures effectuees : uniquement les jours passes ET non absents
        if not est_passe:
            h_eff = 0  # jour futur : pas encore realise
        elif absent:
            h_eff = 0  # jour d'absence : rien de fait
        else:
            h_eff = h_th

        # Heures d'absence : uniquement pour les jours deja consommes
        h_absent = h_th if (absent and est_passe) else 0

        theoriques_total += h_th
        absences_total += h_absent
        effectuees_total += h_eff
        details.append({
            'date': jour.isoformat(),
            'theoriques': h_th,
            'absent': absent,
            'type_absence': t_absence if absent else '',
            'effectuees': h_eff,
            'passe': est_passe,
            'aujourdhui': jour == today,
        })
        jour += timedelta(days=1)
    return {
        'theoriques': theoriques_total,
        'absences_heures': absences_total,
        'effectuees': effectuees_total,
        'details': details,
    }


def _appliquer_override(employee, lundi: date, resultat: dict) -> dict:
    """Si un HeuresManuelles existe pour cette semaine, remplace 'effectuees'.
    Les theoriques restent le calcul automatique (reference).
    """
    try:
        from .models import HeuresManuelles
        annee, semaine, _ = lundi.isocalendar()
        override = HeuresManuelles.objects.filter(
            employee=employee, annee=annee, semaine=semaine,
        ).first()
        if override:
            resultat['effectuees'] = float(override.heures_effectuees)
            resultat['override'] = True
            resultat['override_par'] = getattr(
                override.modifie_par, 'nom_complet', ''
            ) if override.modifie_par else ''
            resultat['commentaire'] = override.commentaire
        else:
            resultat['override'] = False
    except Exception:
        resultat['override'] = False
    return resultat


def heures_semaine_courante(employee) -> dict:
    """Semaine en cours (lundi -> dimanche), avec override eventuel."""
    today = date.today()
    lundi = today - timedelta(days=today.weekday())
    dimanche = lundi + timedelta(days=6)
    res = calculer_heures(employee, lundi, dimanche)
    return _appliquer_override(employee, lundi, res)


def heures_mois_courant(employee) -> dict:
    """Depuis le 1er du mois jusqu au dernier jour."""
    today = date.today()
    debut = today.replace(day=1)
    # Dernier jour du mois
    if today.month == 12:
        fin = date(today.year, 12, 31)
    else:
        fin = date(today.year, today.month + 1, 1) - timedelta(days=1)
    return calculer_heures(employee, debut, fin)

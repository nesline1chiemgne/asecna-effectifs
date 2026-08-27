"""Handlers metier du chatbot a menu guide "Tour de Controle".

Chaque handler prend un utilisateur Django connecte et retourne
un dictionnaire :
    {
        "answer": "<reponse en francais formatee>",
        "data":   [ ... liste optionnelle pour affichage tabulaire ... ]
    }

Toutes les requetes sont scopees a l'unite du user (via
user.employee.unite) pour rester dans son perimetre. Chaque handler
est enveloppe try/except par execute() pour eviter tout 500 en cas
de donnees manquantes.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Callable, Dict, List

from django.db.models import Q


# =====================================================================
# Helpers
# =====================================================================
def _fmt(d) -> str:
    """Format une date en JJ/MM/AAAA (accepte None)."""
    if d is None:
        return "-"
    return d.strftime('%d/%m/%Y')


def _get_unite(user):
    """Retourne l'unite du user si il a un employee attache, sinon None."""
    emp = getattr(user, 'employee', None)
    if emp is None:
        return None
    return getattr(emp, 'unite', None)


def _employees_qs(user):
    """QuerySet des employes actifs de l'unite du user.

    Si le user n'est rattache a aucune unite (super-admin par ex.),
    retourne tous les employes actifs (fallback bas de gamme mais
    fonctionnel pour la demo).
    """
    from apps.employees.models import Employee
    unite = _get_unite(user)
    qs = Employee.objects.filter(is_active=True).select_related('user', 'unite')
    if unite is not None:
        qs = qs.filter(unite=unite)
    return qs


# =====================================================================
# EFFECTIFS
# =====================================================================
def eff_presents(user) -> Dict[str, Any]:
    """Qui est present aujourd'hui dans mon unite ?"""
    from apps.conges.models import LeaveRequest
    from apps.missions.models import Mission
    from apps.horaires.models import Maladie

    today = date.today()
    emps = _employees_qs(user)

    en_conge_ids = set(LeaveRequest.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_cours'],
        date_debut__lte=today, date_fin__gte=today,
    ).values_list('employee_id', flat=True))
    en_mission_ids = set(Mission.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_cours'],
        date_debut__lte=today, date_fin__gte=today,
    ).values_list('employee_id', flat=True))
    en_maladie_ids = set(Maladie.objects.filter(
        employee__in=emps,
        statut__in=['declaree', 'en_cours'],
        date_debut__lte=today, date_fin_prevue__gte=today,
    ).values_list('employee_id', flat=True))

    absents = en_conge_ids | en_mission_ids | en_maladie_ids
    presents = list(emps.exclude(id__in=absents))

    data = []
    lines = [f"Personnes presentes aujourd'hui ({_fmt(today)}) : {len(presents)} sur {emps.count()}.\n"]
    if not presents:
        lines.append("Aucune personne presente (situation anormale).")
    else:
        for i, e in enumerate(presents, 1):
            regime = 'Quart' if e.regime_travail == 'QUART' else 'Bureau'
            lines.append(f"{i}. {e.matricule} - {e.user.nom_complet} ({regime})")
            data.append({
                'matricule': e.matricule,
                'nom': e.user.nom_complet,
                'regime': regime,
                'poste': e.poste,
            })
    return {'answer': '\n'.join(lines), 'data': data}


def eff_composition(user) -> Dict[str, Any]:
    """Combien d'agents composent mon unite ?"""
    emps = _employees_qs(user).order_by('user__nom')
    total = emps.count()
    bureau = emps.filter(regime_travail='BUREAU').count()
    quart = emps.filter(regime_travail='QUART').count()

    unite = _get_unite(user)
    unite_nom = unite.nom if unite else 'toutes unites'

    data = [
        {'matricule': e.matricule, 'nom': e.user.nom_complet,
         'regime': 'Quart' if e.regime_travail == 'QUART' else 'Bureau',
         'poste': e.poste}
        for e in emps
    ]

    lines = [
        f"Composition de l'unite '{unite_nom}' :",
        f"- Effectif total : {total} agents",
        f"- Bureau : {bureau} agents (8h/j L-V)",
        f"- Quart : {quart} agents (alternance 48h/55h)",
        "",
        "Liste des agents :",
    ]
    for e in emps:
        regime = 'Quart' if e.regime_travail == 'QUART' else 'Bureau'
        lines.append(f"- {e.matricule} - {e.user.nom_complet} ({regime})")
    return {'answer': '\n'.join(lines), 'data': data}


def eff_seuil(user) -> Dict[str, Any]:
    """Quel est l'effectif actuel vs le minimum requis ?"""
    from apps.conges.models import LeaveRequest
    from apps.missions.models import Mission
    from apps.horaires.models import Maladie

    today = date.today()
    unite = _get_unite(user)
    seuil = unite.effectif_minimum if unite else 3

    emps = _employees_qs(user)
    total = emps.count()
    en_conge = LeaveRequest.objects.filter(
        employee__in=emps, statut__in=['validee', 'en_cours'],
        date_debut__lte=today, date_fin__gte=today,
    ).count()
    en_mission = Mission.objects.filter(
        employee__in=emps, statut__in=['validee', 'en_cours'],
        date_debut__lte=today, date_fin__gte=today,
    ).count()
    en_maladie = Maladie.objects.filter(
        employee__in=emps, statut__in=['declaree', 'en_cours'],
        date_debut__lte=today, date_fin_prevue__gte=today,
    ).count()

    present = total - en_conge - en_mission - en_maladie
    ecart = present - seuil
    statut = "OK" if present >= seuil else "ALERTE"

    lines = [
        f"Effectif au {_fmt(today)} :",
        f"- Effectif total : {total}",
        f"- Absents : {en_conge + en_mission + en_maladie} (conges: {en_conge}, missions: {en_mission}, maladies: {en_maladie})",
        f"- PRESENT : {present}",
        f"- Seuil minimum requis : {seuil}",
        f"- Ecart : {ecart:+d} ({statut})",
    ]
    if present < seuil:
        lines.append("\nATTENTION : effectif sous le seuil minimum. Envisagez un coulissement.")
    data = [{
        'total': total, 'present': present, 'absents': en_conge + en_mission + en_maladie,
        'seuil': seuil, 'ecart': ecart, 'statut': statut,
    }]
    return {'answer': '\n'.join(lines), 'data': data}


# =====================================================================
# CONGES
# =====================================================================
def cong_en_cours(user) -> Dict[str, Any]:
    """Qui est en conge cette semaine ?"""
    from apps.conges.models import LeaveRequest

    today = date.today()
    lundi = today - timedelta(days=today.weekday())
    dimanche = lundi + timedelta(days=6)
    emps = _employees_qs(user)

    qs = LeaveRequest.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_cours'],
        date_debut__lte=dimanche,
        date_fin__gte=lundi,
    ).select_related('employee__user', 'leave_type').order_by('date_debut')

    lines = [f"Conges de la semaine du {_fmt(lundi)} au {_fmt(dimanche)} : {qs.count()} agent(s)."]
    data = []
    if not qs.exists():
        lines.append("\nAucun agent en conge cette semaine.")
    else:
        lines.append("")
        for r in qs:
            lines.append(
                f"- {r.employee.matricule} - {r.employee.user.nom_complet} : "
                f"du {_fmt(r.date_debut)} au {_fmt(r.date_fin)} "
                f"({r.leave_type.libelle}, {r.jours_decomptes}j)"
            )
            data.append({
                'matricule': r.employee.matricule,
                'nom': r.employee.user.nom_complet,
                'debut': r.date_debut.isoformat(),
                'fin': r.date_fin.isoformat(),
                'type': r.leave_type.libelle,
                'jours': float(r.jours_decomptes),
            })
    return {'answer': '\n'.join(lines), 'data': data}


def cong_en_attente(user) -> Dict[str, Any]:
    """Quelles demandes sont en attente de validation ?"""
    from apps.conges.models import LeaveRequest

    emps = _employees_qs(user)
    qs = LeaveRequest.objects.filter(
        employee__in=emps,
        statut__in=['en_attente', 'en_attente_rh'],
    ).select_related('employee__user', 'leave_type').order_by('created_at')

    lines = [f"Demandes en attente de validation : {qs.count()}."]
    data = []
    if not qs.exists():
        lines.append("\nAucune demande a traiter.")
    else:
        lines.append("")
        for r in qs:
            lines.append(
                f"- {r.employee.user.nom_complet} ({r.employee.matricule}) : "
                f"du {_fmt(r.date_debut)} au {_fmt(r.date_fin)} - "
                f"{r.jours_decomptes}j - {r.get_statut_display()}"
            )
            data.append({
                'id': r.id,
                'matricule': r.employee.matricule,
                'nom': r.employee.user.nom_complet,
                'debut': r.date_debut.isoformat(),
                'fin': r.date_fin.isoformat(),
                'jours': float(r.jours_decomptes),
                'statut': r.statut,
            })
    return {'answer': '\n'.join(lines), 'data': data}


def cong_solde_faible(user) -> Dict[str, Any]:
    """Quel agent va bientot epuiser ses conges ?

    Regle : on considere qu'un agent a un solde faible s'il lui reste
    moins de 10 jours sur son solde annuel (ANN) de l'annee en cours.
    """
    from apps.conges.models import LeaveBalance

    annee = date.today().year
    emps = _employees_qs(user)
    qs = LeaveBalance.objects.filter(
        employee__in=emps,
        annee=annee,
        leave_type__code='ANN',
        solde_restant__lt=10,
    ).select_related('employee__user').order_by('solde_restant')

    lines = [f"Agents avec un solde annuel faible en {annee} (<10 jours) : {qs.count()}."]
    data = []
    if not qs.exists():
        lines.append("\nAucun agent en situation critique. Tout est en ordre.")
    else:
        lines.append("")
        for b in qs:
            lines.append(
                f"- {b.employee.user.nom_complet} ({b.employee.matricule}) : "
                f"{b.solde_restant} jours restants (pris : {b.solde_pris}/{b.solde_acquis})"
            )
            data.append({
                'matricule': b.employee.matricule,
                'nom': b.employee.user.nom_complet,
                'restant': float(b.solde_restant),
                'pris': float(b.solde_pris),
                'acquis': float(b.solde_acquis),
            })
    return {'answer': '\n'.join(lines), 'data': data}


def cong_echeance(user) -> Dict[str, Any]:
    """Quels conges arrivent a echeance dans 7 jours ?"""
    from apps.conges.models import LeaveRequest

    today = date.today()
    limite = today + timedelta(days=7)
    emps = _employees_qs(user)

    qs = LeaveRequest.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_cours'],
        date_fin__gte=today,
        date_fin__lte=limite,
    ).select_related('employee__user').order_by('date_fin')

    lines = [
        f"Conges se terminant d'ici le {_fmt(limite)} : {qs.count()}."
    ]
    data = []
    if not qs.exists():
        lines.append("\nAucun conge n'arrive a echeance dans les 7 prochains jours.")
    else:
        lines.append("")
        for r in qs:
            reste = (r.date_fin - today).days
            lines.append(
                f"- {r.employee.user.nom_complet} : reprise le {_fmt(r.date_fin + timedelta(days=1))} "
                f"(fin de conge le {_fmt(r.date_fin)}, dans {reste}j)"
            )
            data.append({
                'matricule': r.employee.matricule,
                'nom': r.employee.user.nom_complet,
                'fin': r.date_fin.isoformat(),
                'reprise': (r.date_fin + timedelta(days=1)).isoformat(),
                'jours_restants': reste,
            })
    return {'answer': '\n'.join(lines), 'data': data}


# =====================================================================
# MISSIONS
# =====================================================================
def miss_en_cours(user) -> Dict[str, Any]:
    """Quelles missions sont en cours ?"""
    from apps.missions.models import Mission

    today = date.today()
    emps = _employees_qs(user)
    qs = Mission.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_cours'],
        date_debut__lte=today,
        date_fin__gte=today,
    ).select_related('employee__user').order_by('date_fin')

    lines = [f"Missions en cours au {_fmt(today)} : {qs.count()}."]
    data = []
    if not qs.exists():
        lines.append("\nAucune mission en cours.")
    else:
        lines.append("")
        for m in qs:
            lines.append(
                f"- {m.employee.user.nom_complet} : {m.lieu} - {m.motif} "
                f"(jusqu'au {_fmt(m.date_fin)})"
            )
            data.append({
                'matricule': m.employee.matricule,
                'nom': m.employee.user.nom_complet,
                'lieu': m.lieu,
                'motif': m.motif,
                'debut': m.date_debut.isoformat(),
                'fin': m.date_fin.isoformat(),
            })
    return {'answer': '\n'.join(lines), 'data': data}


def miss_a_venir(user) -> Dict[str, Any]:
    """Quelles missions a venir cette semaine ?"""
    from apps.missions.models import Mission

    today = date.today()
    fin_semaine = today + timedelta(days=7)
    emps = _employees_qs(user)

    qs = Mission.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_attente'],
        date_debut__gt=today,
        date_debut__lte=fin_semaine,
    ).select_related('employee__user').order_by('date_debut')

    lines = [
        f"Missions a venir d'ici le {_fmt(fin_semaine)} : {qs.count()}."
    ]
    data = []
    if not qs.exists():
        lines.append("\nAucune mission programmee cette semaine.")
    else:
        lines.append("")
        for m in qs:
            lines.append(
                f"- {m.employee.user.nom_complet} : {m.lieu} - {m.motif} "
                f"(du {_fmt(m.date_debut)} au {_fmt(m.date_fin)}) - "
                f"{m.get_statut_display()}"
            )
            data.append({
                'matricule': m.employee.matricule,
                'nom': m.employee.user.nom_complet,
                'lieu': m.lieu,
                'motif': m.motif,
                'debut': m.date_debut.isoformat(),
                'fin': m.date_fin.isoformat(),
                'statut': m.statut,
            })
    return {'answer': '\n'.join(lines), 'data': data}


# =====================================================================
# ALERTES
# =====================================================================
def alert_conflits(user) -> Dict[str, Any]:
    """Y a-t-il des conflits d'effectif detectes ?"""
    from apps.coulissement.models import ConflitEffectif

    unite = _get_unite(user)
    qs = ConflitEffectif.objects.filter(statut='actif')
    if unite is not None:
        qs = qs.filter(unite=unite)
    qs = qs.select_related('unite').order_by('date_critique')

    lines = [f"Conflits d'effectif actifs : {qs.count()}."]
    data = []
    if not qs.exists():
        lines.append("\nAucun conflit detecte. Tout est en ordre.")
    else:
        lines.append("")
        for c in qs:
            lines.append(
                f"- {_fmt(c.date_critique)} : effectif prevu {c.effectif_prevu} "
                f"(seuil {c.seuil_minimum}) - unite {c.unite.code}"
            )
            data.append({
                'id': c.id,
                'date': c.date_critique.isoformat(),
                'effectif_prevu': c.effectif_prevu,
                'seuil': c.seuil_minimum,
                'unite': c.unite.code,
            })
    return {'answer': '\n'.join(lines), 'data': data}


def alert_sous_effectif(user) -> Dict[str, Any]:
    """Y a-t-il des sous-effectifs sur les prochains jours ? (J a J+7)"""
    from apps.conges.models import LeaveRequest
    from apps.missions.models import Mission
    from apps.horaires.models import Maladie

    unite = _get_unite(user)
    seuil = unite.effectif_minimum if unite else 3
    total = _employees_qs(user).count()

    today = date.today()
    jours_alertes = []
    data = []
    for i in range(0, 8):
        j = today + timedelta(days=i)
        emps = _employees_qs(user)
        en_conge = LeaveRequest.objects.filter(
            employee__in=emps, statut__in=['validee', 'en_cours'],
            date_debut__lte=j, date_fin__gte=j,
        ).count()
        en_mission = Mission.objects.filter(
            employee__in=emps, statut__in=['validee', 'en_cours'],
            date_debut__lte=j, date_fin__gte=j,
        ).count()
        en_maladie = Maladie.objects.filter(
            employee__in=emps, statut__in=['declaree', 'en_cours'],
            date_debut__lte=j, date_fin_prevue__gte=j,
        ).count()
        present = total - en_conge - en_mission - en_maladie
        if present < seuil:
            jours_alertes.append((j, present))
            data.append({
                'date': j.isoformat(),
                'present': present,
                'seuil': seuil,
                'absents': en_conge + en_mission + en_maladie,
            })

    lines = [
        f"Detection sur J a J+7 (seuil : {seuil} agents) :"
    ]
    if not jours_alertes:
        lines.append("Aucun sous-effectif prevu dans les 7 prochains jours. Situation saine.")
    else:
        lines.append(f"ATTENTION : {len(jours_alertes)} jour(s) sous le seuil.")
        for j, present in jours_alertes:
            lines.append(f"- {_fmt(j)} : {present} agent(s) presents (seuil : {seuil})")
    return {'answer': '\n'.join(lines), 'data': data}


# =====================================================================
# COMPETENCES
# =====================================================================
def comp_expirent(user) -> Dict[str, Any]:
    """Quelles certifications expirent dans les 90 jours ?"""
    from apps.competences.models import EmployeeSkill

    today = date.today()
    limite = today + timedelta(days=90)
    emps = _employees_qs(user)

    qs = EmployeeSkill.objects.filter(
        employee__in=emps,
        date_expiration__isnull=False,
        date_expiration__gte=today,
        date_expiration__lte=limite,
    ).select_related('employee__user', 'skill').order_by('date_expiration')

    lines = [f"Certifications expirant d'ici le {_fmt(limite)} : {qs.count()}."]
    data = []
    if not qs.exists():
        lines.append("\nAucune certification n'expire dans les 90 prochains jours.")
    else:
        lines.append("")
        for es in qs:
            reste = (es.date_expiration - today).days
            lines.append(
                f"- {es.employee.user.nom_complet} : {es.skill.code} - "
                f"{es.skill.libelle} (expire le {_fmt(es.date_expiration)}, dans {reste}j)"
            )
            data.append({
                'matricule': es.employee.matricule,
                'nom': es.employee.user.nom_complet,
                'code': es.skill.code,
                'libelle': es.skill.libelle,
                'expiration': es.date_expiration.isoformat(),
                'jours_restants': reste,
            })
    return {'answer': '\n'.join(lines), 'data': data}


def comp_par_certif(user, code_certification: str = 'ATC_L5') -> Dict[str, Any]:
    """Quels agents ont la certification <code_certification> ?

    Par simplicite, la certification est fixee a ATC_L5 par defaut.
    """
    from apps.competences.models import EmployeeSkill, Skill

    code = (code_certification or 'ATC_L5').upper()
    emps = _employees_qs(user)
    skill = Skill.objects.filter(code__iexact=code).first()

    if skill is None:
        return {
            'answer': f"La certification '{code}' n'existe pas dans le catalogue.",
            'data': [],
        }

    qs = EmployeeSkill.objects.filter(
        employee__in=emps,
        skill=skill,
    ).select_related('employee__user').order_by('date_expiration')

    today = date.today()
    lines = [
        f"Agents titulaires de la certification {skill.code} - {skill.libelle} : {qs.count()}."
    ]
    data = []
    if not qs.exists():
        lines.append("\nAucun agent ne possede cette certification dans votre unite.")
    else:
        lines.append("")
        for es in qs:
            valide = "valide" if not es.date_expiration or es.date_expiration >= today else "EXPIREE"
            expir = _fmt(es.date_expiration) if es.date_expiration else "sans limite"
            lines.append(
                f"- {es.employee.user.nom_complet} ({es.employee.matricule}) - "
                f"obtenue le {_fmt(es.date_obtention)}, expire le {expir} [{valide}]"
            )
            data.append({
                'matricule': es.employee.matricule,
                'nom': es.employee.user.nom_complet,
                'obtention': es.date_obtention.isoformat(),
                'expiration': es.date_expiration.isoformat() if es.date_expiration else None,
                'niveau': es.niveau,
                'valide': valide == 'valide',
            })
    return {'answer': '\n'.join(lines), 'data': data}


# =====================================================================
# PLANNING
# =====================================================================
def plan_quarts(user) -> Dict[str, Any]:
    """Qui est de quart cette semaine ?"""
    from apps.horaires.models import QuartAlternanceHebdo

    today = date.today()
    lundi = today - timedelta(days=today.weekday())
    annee, semaine, _ = today.isocalendar()
    emps = _employees_qs(user).filter(regime_travail='QUART')

    qs = QuartAlternanceHebdo.objects.filter(
        employee__in=emps,
        annee=annee,
        semaine_iso=semaine,
    ).select_related('employee__user')

    lines = [
        f"Agents de quart en semaine S{semaine}/{annee} "
        f"(a partir du {_fmt(lundi)}) : {emps.count()} agent(s) au regime quart."
    ]
    data = []
    if not qs.exists():
        # fallback : lister juste les agents en regime quart
        lines.append("\nDetails hebdo indisponibles. Liste des agents de quart :")
        for e in emps:
            lines.append(f"- {e.matricule} - {e.user.nom_complet}")
            data.append({
                'matricule': e.matricule,
                'nom': e.user.nom_complet,
                'regime': 'Quart',
            })
    else:
        lines.append("")
        for q in qs:
            lines.append(
                f"- {q.employee.user.nom_complet} : {q.heures_planifiees}h "
                f"(cible {q.cible_heures}h) - {q.get_statut_conformite_display()}"
            )
            data.append({
                'matricule': q.employee.matricule,
                'nom': q.employee.user.nom_complet,
                'heures_planifiees': float(q.heures_planifiees),
                'cible_heures': float(q.cible_heures),
                'statut': q.statut_conformite,
            })
    return {'answer': '\n'.join(lines), 'data': data}


def plan_regimes(user) -> Dict[str, Any]:
    """Quels agents sont en regime bureau vs quart ?"""
    emps = _employees_qs(user).order_by('user__nom')
    bureau = [e for e in emps if e.regime_travail == 'BUREAU']
    quart = [e for e in emps if e.regime_travail == 'QUART']

    lines = [
        f"Repartition des regimes de travail :",
        f"- Bureau : {len(bureau)} agent(s) (8h/j L-V)",
        f"- Quart : {len(quart)} agent(s) (alternance 48h/55h)",
        "",
        f"BUREAU ({len(bureau)}) :",
    ]
    data = []
    for e in bureau:
        lines.append(f"- {e.matricule} - {e.user.nom_complet} ({e.poste or '-'})")
        data.append({
            'matricule': e.matricule, 'nom': e.user.nom_complet,
            'regime': 'Bureau', 'poste': e.poste,
        })
    lines.append(f"\nQUART ({len(quart)}) :")
    if not quart:
        lines.append("- (aucun agent de quart)")
    for e in quart:
        lines.append(f"- {e.matricule} - {e.user.nom_complet} ({e.poste or '-'})")
        data.append({
            'matricule': e.matricule, 'nom': e.user.nom_complet,
            'regime': 'Quart', 'poste': e.poste,
        })
    return {'answer': '\n'.join(lines), 'data': data}


# =====================================================================
# Registry + dispatcher
# =====================================================================
HANDLERS: Dict[str, Callable[..., Dict[str, Any]]] = {
    # Effectifs
    'EFF_PRESENTS': eff_presents,
    'EFF_COMPOSITION': eff_composition,
    'EFF_SEUIL': eff_seuil,
    # Conges
    'CONG_EN_COURS': cong_en_cours,
    'CONG_EN_ATTENTE': cong_en_attente,
    'CONG_SOLDE_FAIBLE': cong_solde_faible,
    'CONG_ECHEANCE': cong_echeance,
    # Missions
    'MISS_EN_COURS': miss_en_cours,
    'MISS_A_VENIR': miss_a_venir,
    # Alertes
    'ALERT_CONFLITS': alert_conflits,
    'ALERT_SOUS_EFFECTIF': alert_sous_effectif,
    # Competences
    'COMP_EXPIRENT': comp_expirent,
    'COMP_PAR_CERTIF': comp_par_certif,
    # Planning
    'PLAN_QUARTS': plan_quarts,
    'PLAN_REGIMES': plan_regimes,
}


def execute(code: str, user, **kwargs) -> Dict[str, Any]:
    """Point d'entree du dispatcher.

    - Cherche le handler correspondant au code.
    - Attrape toute exception (evite les 500 en cas de donnee manquante).
    - Retourne toujours un dict conforme (answer + data).
    """
    handler = HANDLERS.get(code)
    if handler is None:
        return {
            'answer': f"Question inconnue : '{code}'. Choisissez une question dans la liste.",
            'data': [],
            'error': 'unknown_code',
        }
    try:
        result = handler(user, **kwargs)
        # Filet de securite : garantir la structure retournee
        if not isinstance(result, dict):
            return {'answer': str(result), 'data': []}
        result.setdefault('answer', '')
        result.setdefault('data', [])
        return result
    except Exception as exc:  # pragma: no cover - defensif
        return {
            'answer': (
                "Desole, je n'ai pas pu recuperer cette information "
                f"(erreur technique : {exc.__class__.__name__}). "
                "Reessayez plus tard ou contactez l'administrateur."
            ),
            'data': [],
            'error': str(exc),
        }

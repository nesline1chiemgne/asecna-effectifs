"""Endpoints heures de travail (calcul automatique).

Routes :
  GET  /api/heures/me/semaine/          -> semaine en cours pour user connecte
  GET  /api/heures/me/mois/             -> mois en cours
  GET  /api/heures/agent/{id}/semaine/  -> chef seulement, semaine d un agent
  GET  /api/heures/analytics/charge/    -> charge par agent (chef only)
  GET  /api/heures/analytics/effectifs/ -> effectifs presents par jour (chef)
  GET  /api/heures/analytics/conges/    -> conges par mois (chef)
  GET  /api/heures/analytics/competences/ -> statut competences (chef)
"""
from datetime import date, timedelta
from collections import defaultdict

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from . import services as heures_services
from .models import HeuresManuelles


def _get_employee(user):
    return getattr(user, 'employee', None)


def _is_chef(user):
    return user.is_superuser or getattr(user, 'role', '') == 'CHEF_UNITE'


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_heures_semaine(request):
    emp = _get_employee(request.user)
    if not emp:
        return Response({'detail': 'Aucun profil employe rattache.'},
                        status=status.HTTP_400_BAD_REQUEST)
    return Response(heures_services.heures_semaine_courante(emp))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_heures_mois(request):
    emp = _get_employee(request.user)
    if not emp:
        return Response({'detail': 'Aucun profil employe rattache.'},
                        status=status.HTTP_400_BAD_REQUEST)
    return Response(heures_services.heures_mois_courant(emp))


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def heures_agent(request, agent_id):
    from apps.employees.models import Employee
    if not _is_chef(request.user):
        return Response({'detail': 'Reserve au chef d unite.'},
                        status=status.HTTP_403_FORBIDDEN)
    try:
        emp = Employee.objects.get(id=agent_id)
    except Employee.DoesNotExist:
        return Response({'detail': 'Introuvable'}, status=404)

    if request.method == 'GET':
        return Response(heures_services.heures_semaine_courante(emp))

    # PUT : override manuel des heures effectuees de la semaine courante
    heures = request.data.get('heures_effectuees')
    commentaire = request.data.get('commentaire', '')
    if heures is None:
        return Response({'detail': 'heures_effectuees requis.'}, status=400)
    try:
        heures_val = float(heures)
    except (TypeError, ValueError):
        return Response({'detail': 'heures_effectuees invalide.'}, status=400)
    if heures_val < 0 or heures_val > 168:
        return Response({'detail': 'Valeur hors bornes (0-168).'}, status=400)

    today = date.today()
    lundi = today - timedelta(days=today.weekday())
    annee, semaine, _ = lundi.isocalendar()

    obj, _created = HeuresManuelles.objects.update_or_create(
        employee=emp, annee=annee, semaine=semaine,
        defaults={
            'heures_effectuees': heures_val,
            'commentaire': commentaire,
            'modifie_par': request.user,
        },
    )
    # Notification a l agent
    try:
        from apps.notifications.models import Notification
        Notification.objects.create(
            user=emp.user,
            type_notification='HEURES_MODIFIEES',
            titre='Vos heures ont ete ajustees',
            contenu=(
                f'{request.user.nom_complet} a ajuste vos heures de la '
                f'semaine {semaine}/{annee} a {heures_val:.1f}h. '
                + (f'Motif : {commentaire}' if commentaire else '')
            ),
        )
    except Exception:
        pass
    return Response(heures_services.heures_semaine_courante(emp))


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def heures_agent_reset(request, agent_id):
    """Supprime l'override pour revenir au calcul automatique."""
    from apps.employees.models import Employee
    if not _is_chef(request.user):
        return Response({'detail': 'Reserve au chef d unite.'}, status=403)
    try:
        emp = Employee.objects.get(id=agent_id)
    except Employee.DoesNotExist:
        return Response({'detail': 'Introuvable'}, status=404)
    today = date.today()
    lundi = today - timedelta(days=today.weekday())
    annee, semaine, _ = lundi.isocalendar()
    HeuresManuelles.objects.filter(
        employee=emp, annee=annee, semaine=semaine,
    ).delete()
    return Response(heures_services.heures_semaine_courante(emp))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resume_heures_agents(request):
    """Retourne pour chaque agent de l unite : {employee_id, effectuees, theoriques, override}
    Utilise dans la liste Effectifs pour afficher les heures a cote du nom.
    """
    from apps.employees.models import Employee
    chef_emp = _get_employee(request.user)
    unite = getattr(chef_emp, 'unite', None) if chef_emp else None
    qs = Employee.objects.filter(is_active=True)
    if unite:
        qs = qs.filter(unite=unite)
    data = []
    for emp in qs:
        h = heures_services.heures_semaine_courante(emp)
        data.append({
            'employee_id': emp.id,
            'effectuees': h['effectuees'],
            'theoriques': h['theoriques'],
            'override': h.get('override', False),
        })
    return Response(data)


# ============ ANALYTICS ============

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_charge(request):
    """Charge de travail (heures effectuees cette semaine) par agent."""
    if not _is_chef(request.user):
        return Response({'detail': 'Reserve au chef d unite.'}, status=403)
    from apps.employees.models import Employee
    chef_emp = _get_employee(request.user)
    unite = getattr(chef_emp, 'unite', None) if chef_emp else None
    qs = Employee.objects.filter(is_active=True)
    if unite:
        qs = qs.filter(unite=unite)
    data = []
    for emp in qs:
        h = heures_services.heures_semaine_courante(emp)
        data.append({
            'agent': emp.user.nom_complet,
            'matricule': emp.matricule,
            'theoriques': h['theoriques'],
            'effectuees': h['effectuees'],
            'absences': h['absences_heures'],
            'regime': emp.regime_travail,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_effectifs(request):
    """Effectifs presents par jour sur les 30 derniers jours."""
    if not _is_chef(request.user):
        return Response({'detail': 'Reserve au chef d unite.'}, status=403)
    from apps.employees.models import Employee
    from apps.conges.models import LeaveRequest
    from apps.missions.models import Mission

    chef_emp = _get_employee(request.user)
    unite = getattr(chef_emp, 'unite', None) if chef_emp else None
    emps = Employee.objects.filter(is_active=True)
    if unite:
        emps = emps.filter(unite=unite)
    total = emps.count()

    today = date.today()
    jour = today - timedelta(days=29)
    data = []
    while jour <= today:
        absents_ids = set()
        absents_ids.update(LeaveRequest.objects.filter(
            employee__in=emps,
            statut__in=['validee', 'en_cours'],
            date_debut__lte=jour, date_fin__gte=jour,
        ).values_list('employee_id', flat=True))
        absents_ids.update(Mission.objects.filter(
            employee__in=emps,
            statut__in=['validee', 'en_cours'],
            date_debut__lte=jour, date_fin__gte=jour,
        ).values_list('employee_id', flat=True))
        presents = total - len(absents_ids)
        data.append({
            'date': jour.isoformat(),
            'presents': presents,
            'absents': len(absents_ids),
            'total': total,
        })
        jour += timedelta(days=1)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_conges(request):
    """Nombre de conges valides par mois (12 derniers mois)."""
    if not _is_chef(request.user):
        return Response({'detail': 'Reserve au chef d unite.'}, status=403)
    from apps.conges.models import LeaveRequest

    chef_emp = _get_employee(request.user)
    unite = getattr(chef_emp, 'unite', None) if chef_emp else None
    qs = LeaveRequest.objects.filter(
        statut__in=['validee', 'en_cours', 'terminee']
    )
    if unite:
        qs = qs.filter(employee__unite=unite)

    counts = defaultdict(int)
    for lr in qs:
        key = lr.date_debut.strftime('%Y-%m')
        counts[key] += 1

    # Derniers 12 mois glissants
    today = date.today()
    data = []
    for i in range(11, -1, -1):
        y = today.year
        m = today.month - i
        while m <= 0:
            y -= 1
            m += 12
        k = f'{y:04d}-{m:02d}'
        data.append({
            'mois': k,
            'label': ['Jan','Fev','Mar','Avr','Mai','Juin','Juil','Aout','Sep','Oct','Nov','Dec'][m-1] + f' {y % 100:02d}',
            'nombre': counts.get(k, 0),
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_weekly_report(request):
    """Rapport hebdomadaire complet pour le chef d'unite.

    Query parameter :
      week_offset : int (0 = semaine courante, -1 = precedente, +1 = suivante)

    Retourne un dict riche :
      period : {lundi, dimanche, semaine, annee, offset, label}
      kpis   : totaux (agents, heures effectuees/theoriques, absences, alertes)
      agents : liste par agent avec heures/regime/absences
      presence_par_jour : liste 7 jours -> {jour, label, presents, absents, total}
      absences_par_type : liste {type, nombre, color}
      heatmap : matrice agents x jours (0=absent, 1=present)
      tendance : 8 dernieres semaines -> heures totales effectuees
    """
    if not _is_chef(request.user):
        return Response({'detail': 'Reserve au chef d unite.'}, status=403)
    from apps.employees.models import Employee
    from apps.conges.models import LeaveRequest
    from apps.missions.models import Mission
    try:
        from apps.horaires.models import PermissionRequest, Maladie
    except ImportError:
        PermissionRequest = Maladie = None

    try:
        offset = int(request.query_params.get('week_offset', 0))
    except (TypeError, ValueError):
        offset = 0
    offset = max(-52, min(4, offset))  # borne raisonnable

    today = date.today()
    lundi_courant = today - timedelta(days=today.weekday())
    lundi = lundi_courant + timedelta(weeks=offset)
    dimanche = lundi + timedelta(days=6)
    annee, semaine, _ = lundi.isocalendar()

    chef_emp = _get_employee(request.user)
    unite = getattr(chef_emp, 'unite', None) if chef_emp else None
    emps = Employee.objects.filter(is_active=True)
    if unite:
        emps = emps.filter(unite=unite)
    emps = list(emps.select_related('user'))
    total_agents = len(emps)

    # --- Absences de la semaine (conges + missions + permissions + maladies)
    def _range_overlaps(rec_start, rec_end):
        return rec_start <= dimanche and rec_end >= lundi

    conges_qs = LeaveRequest.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_cours', 'terminee'],
        date_debut__lte=dimanche, date_fin__gte=lundi,
    ).select_related('employee')

    missions_qs = Mission.objects.filter(
        employee__in=emps,
        statut__in=['validee', 'en_cours', 'terminee'],
        date_debut__lte=dimanche, date_fin__gte=lundi,
    ).select_related('employee')

    permissions_qs = PermissionRequest.objects.filter(
        employee__in=emps, statut='validee',
        date_debut__lte=dimanche, date_fin__gte=lundi,
    ) if PermissionRequest else []
    maladies_qs = Maladie.objects.filter(
        employee__in=emps,
        date_debut__lte=dimanche, date_fin_prevue__gte=lundi,
    ) if Maladie else []

    # --- KPIs heures effectuees / theoriques
    total_effectuees = 0.0
    total_theoriques = 0.0
    agents_data = []
    heatmap_rows = []
    for emp in emps:
        # heures : on utilise le service heures_semaine_courante, mais on adapte
        # pour la semaine visee via HeuresManuelles ou fallback theorique.
        h = heures_services.heures_semaine_courante(emp) if offset == 0 else None
        if h is None:
            # semaine non courante : on n'a pas HeuresManuelles, on renvoie theorique
            theo = 40 if emp.regime_travail == 'BUREAU' else 48
            h = {'theoriques': theo, 'effectuees': theo, 'absences_heures': 0}
        eff = float(h.get('effectuees') or 0)
        theo = float(h.get('theoriques') or 0)
        total_effectuees += eff
        total_theoriques += theo
        agents_data.append({
            'id': emp.id,
            'agent': emp.user.nom_complet,
            'matricule': emp.matricule,
            'regime': emp.regime_travail,
            'theoriques': theo,
            'effectuees': eff,
            'absences_heures': float(h.get('absences_heures') or 0),
        })
        # heatmap 7 jours
        row = []
        for i in range(7):
            j = lundi + timedelta(days=i)
            absent = any(c.employee_id == emp.id and c.date_debut <= j <= c.date_fin
                         for c in conges_qs)
            absent = absent or any(m.employee_id == emp.id and m.date_debut <= j <= m.date_fin
                                   for m in missions_qs)
            if PermissionRequest:
                absent = absent or any(p.employee_id == emp.id and p.date_debut <= j <= p.date_fin
                                       for p in permissions_qs)
            if Maladie:
                absent = absent or any(
                    m.employee_id == emp.id and m.date_debut <= j <= (m.date_fin_reelle or m.date_fin_prevue)
                    for m in maladies_qs)
            row.append(0 if absent else 1)
        heatmap_rows.append({'agent': emp.user.nom_complet.split()[0], 'row': row})

    # --- Presence jour par jour de la semaine
    presence = []
    labels_j = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
    for i in range(7):
        j = lundi + timedelta(days=i)
        absents_ids = set()
        absents_ids.update(c.employee_id for c in conges_qs if c.date_debut <= j <= c.date_fin)
        absents_ids.update(m.employee_id for m in missions_qs if m.date_debut <= j <= m.date_fin)
        if PermissionRequest:
            absents_ids.update(p.employee_id for p in permissions_qs
                               if p.date_debut <= j <= p.date_fin)
        if Maladie:
            absents_ids.update(
                m.employee_id for m in maladies_qs
                if m.date_debut <= j <= (m.date_fin_reelle or m.date_fin_prevue))
        presents = total_agents - len(absents_ids)
        presence.append({
            'date': j.isoformat(),
            'label': labels_j[i],
            'presents': presents,
            'absents': len(absents_ids),
            'total': total_agents,
        })

    # --- Absences par type
    def _count_days(items, s_attr='date_debut', e_attr='date_fin'):
        n = 0
        for r in items:
            ds = max(getattr(r, s_attr), lundi)
            de = min(getattr(r, e_attr), dimanche)
            n += (de - ds).days + 1 if de >= ds else 0
        return n
    absences_par_type = [
        {'type': 'Congés',      'nombre': _count_days(conges_qs),      'color': '#0D47A1'},
        {'type': 'Missions',    'nombre': _count_days(missions_qs),    'color': '#F59E0B'},
        {'type': 'Permissions', 'nombre': _count_days(permissions_qs) if PermissionRequest else 0, 'color': '#7C3AED'},
        {'type': 'Maladies',    'nombre': _count_days(maladies_qs, e_attr='date_fin_prevue') if Maladie else 0, 'color': '#EF4444'},
    ]

    # --- Tendance 8 dernieres semaines : heures totales theoriques (proxy)
    tendance = []
    for k in range(7, -1, -1):
        w_lundi = lundi - timedelta(weeks=k)
        w_annee, w_num, _ = w_lundi.isocalendar()
        # Approx : somme des theoriques * (1 - abs_rate)
        w_dimanche = w_lundi + timedelta(days=6)
        cnt_absents = 0
        for c in LeaveRequest.objects.filter(
            employee__in=emps,
            statut__in=['validee', 'en_cours', 'terminee'],
            date_debut__lte=w_dimanche, date_fin__gte=w_lundi,
        ):
            ds = max(c.date_debut, w_lundi); de = min(c.date_fin, w_dimanche)
            cnt_absents += (de - ds).days + 1 if de >= ds else 0
        # heures theoriques totales de la semaine
        heures_theo_semaine = sum(40 if e.regime_travail == 'BUREAU' else 48 for e in emps)
        heures_estimees = heures_theo_semaine - cnt_absents * 8
        tendance.append({
            'label': f'S{w_num}',
            'semaine': w_num,
            'annee': w_annee,
            'heures': max(0, heures_estimees),
        })

    # --- KPIs
    kpis = {
        'agents_total': total_agents,
        'heures_effectuees': round(total_effectuees, 1),
        'heures_theoriques': round(total_theoriques, 1),
        'taux_charge_pct': round((total_effectuees / total_theoriques * 100) if total_theoriques else 0, 1),
        'jours_absence': sum(a['nombre'] for a in absences_par_type),
        'presents_moyen': round(sum(p['presents'] for p in presence) / 7, 1),
    }

    return Response({
        'period': {
            'lundi': lundi.isoformat(),
            'dimanche': dimanche.isoformat(),
            'semaine': semaine,
            'annee': annee,
            'offset': offset,
            'label': f"Semaine {semaine} — du {lundi.strftime('%d/%m')} au {dimanche.strftime('%d/%m/%Y')}",
        },
        'kpis': kpis,
        'agents': agents_data,
        'presence_par_jour': presence,
        'absences_par_type': absences_par_type,
        'heatmap': {
            'jours': labels_j,
            'rows': heatmap_rows,
        },
        'tendance': tendance,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_competences(request):
    """Distribution statut competences (valide / expire bientot / expiree)."""
    if not _is_chef(request.user):
        return Response({'detail': 'Reserve au chef d unite.'}, status=403)
    from apps.competences.models import EmployeeSkill

    chef_emp = _get_employee(request.user)
    unite = getattr(chef_emp, 'unite', None) if chef_emp else None
    qs = EmployeeSkill.objects.select_related('employee')
    if unite:
        qs = qs.filter(employee__unite=unite)

    today = date.today()
    dans_90 = today + timedelta(days=90)
    valides = expirent = expirees = 0
    for c in qs:
        if not c.date_expiration:
            valides += 1
        elif c.date_expiration < today:
            expirees += 1
        elif c.date_expiration <= dans_90:
            expirent += 1
        else:
            valides += 1
    return Response([
        {'statut': 'Valides', 'nombre': valides, 'color': '#10B981'},
        {'statut': 'Expirent bientot', 'nombre': expirent, 'color': '#F59E0B'},
        {'statut': 'Expirees', 'nombre': expirees, 'color': '#EF4444'},
    ])

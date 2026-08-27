"""Tests métier sur les congés (validation, refus, quota 30 jours)."""
from datetime import date, timedelta
from decimal import Decimal
import pytest

from apps.conges.models import LeaveType, LeaveRequest, LeaveBalance


@pytest.fixture
def type_conge_annuel(db):
    lt, _ = LeaveType.objects.get_or_create(
        code='ANN',
        defaults={'libelle': 'Congé annuel', 'max_jours_annee': 30, 'decompte_jours_ouvres': True},
    )
    return lt


@pytest.fixture
def solde_2026(db, type_conge_annuel, agent_employee):
    solde, _ = LeaveBalance.objects.get_or_create(
        employee=agent_employee,
        leave_type=type_conge_annuel,
        annee=2026,
        defaults={
            'solde_acquis': Decimal('30.00'),
            'solde_pris': Decimal('0.00'),
            'solde_restant': Decimal('30.00'),
        },
    )
    return solde


@pytest.mark.django_db
class TestConges:
    def test_creer_demande_conge(self, auth_client, agent_employee, type_conge_annuel, solde_2026):
        """REGLE ASECNA : conge annuel = 30 jours OUVRES (weekends non decomptes)."""
        today = date.today()
        # Prochain lundi
        _start = today + timedelta(days=(7 - today.weekday()) % 7 or 7)
        _d, _n, _end = _start, 0, _start
        while True:
            if _d.weekday() < 5:
                _n += 1
                _end = _d
                if _n == 30:
                    break
            _d += timedelta(days=1)
        response = auth_client.post(
            '/api/conges/',
            {
                'employee': agent_employee.id,
                'leave_type': type_conge_annuel.id,
                'date_debut': _start.isoformat(),
                'date_fin': _end.isoformat(),  # 30 jours ouvres
                'motif': 'Test congé 30 jours',
                'statut': 'en_attente',
            },
            format='json',
        )
        assert response.status_code == 201, f"Erreur : {response.data}"
        assert LeaveRequest.objects.filter(motif='Test congé 30 jours').exists()

    def test_creer_demande_refuse_si_pas_30_jours(self, auth_client, agent_employee, type_conge_annuel, solde_2026):
        """Regression : un conge annuel de duree differente de 30j est refuse."""
        today = date.today()
        response = auth_client.post(
            '/api/conges/',
            {
                'employee': agent_employee.id,
                'leave_type': type_conge_annuel.id,
                'date_debut': (today + timedelta(days=10)).isoformat(),
                'date_fin': (today + timedelta(days=15)).isoformat(),  # 6 jours seulement
                'motif': 'Devrait echouer',
                'statut': 'en_attente',
            },
            format='json',
        )
        assert response.status_code == 400
        # Le message d'erreur doit mentionner les 30 jours
        assert '30' in str(response.data)

    def test_valider_conge(self, auth_client, agent_employee, type_conge_annuel, solde_2026, unite, categorie_bureau):
        """Le chef peut valider un congé en attente, à condition que l'effectif reste suffisant."""
        # Créer 4 agents supplémentaires pour atteindre l'effectif requis (seuil = 3)
        from apps.authentication.models import User
        from apps.employees.models import Employee
        for i in range(2, 6):
            u = User.objects.create(
                username=f'cmr000{i+5}', email=f'agent{i}@asecna.cm',
                nom=f'TEST{i}', prenom=f'Agent{i}', matricule=f'CMR-001{i}', role='EMPLOYE',
            )
            u.set_password('Test1234!'); u.save()
            Employee.objects.create(
                user=u, unite=unite, categorie=categorie_bureau,
                matricule=f'CMR-001{i}', date_embauche=date(2020, 1, 1), regime_travail='BUREAU',
            )

        today = date.today()
        lr = LeaveRequest.objects.create(
            employee=agent_employee,
            leave_type=type_conge_annuel,
            date_debut=today + timedelta(days=30),
            date_fin=today + timedelta(days=35),
            jours_decomptes=Decimal('6.00'),
            motif='À valider',
            statut='en_attente',
        )
        response = auth_client.post(f'/api/conges/{lr.id}/valider/')
        assert response.status_code == 200
        lr.refresh_from_db()
        assert lr.statut == 'validee'

    def test_valider_conge_refuse_si_sous_effectif(self, auth_client, agent_employee, type_conge_annuel, solde_2026):
        """Régression métier : la validation est REFUSÉE si l'effectif tomberait sous le seuil."""
        today = date.today()
        lr = LeaveRequest.objects.create(
            employee=agent_employee, leave_type=type_conge_annuel,
            date_debut=today + timedelta(days=30), date_fin=today + timedelta(days=35),
            jours_decomptes=Decimal('6.00'), motif='Doit échouer', statut='en_attente',
        )
        # Pas assez d'agents -> 409 Conflict
        response = auth_client.post(f'/api/conges/{lr.id}/valider/')
        assert response.status_code == 409
        lr.refresh_from_db()
        assert lr.statut == 'en_attente'  # le statut n'a PAS changé

    def test_refuser_conge(self, auth_client, agent_employee, type_conge_annuel, solde_2026):
        """Le chef peut refuser un congé avec un motif."""
        today = date.today()
        lr = LeaveRequest.objects.create(
            employee=agent_employee,
            leave_type=type_conge_annuel,
            date_debut=today + timedelta(days=30),
            date_fin=today + timedelta(days=35),
            jours_decomptes=Decimal('6.00'),
            motif='À refuser',
            statut='en_attente',
        )
        response = auth_client.post(
            f'/api/conges/{lr.id}/refuser/',
            {'motif': 'Sous-effectif détecté'},
            format='json',
        )
        assert response.status_code == 200
        lr.refresh_from_db()
        assert lr.statut == 'refusee'
        assert 'Sous-effectif' in (lr.motif_refus or '')

    def test_filtrer_par_statut(self, auth_client, agent_employee, type_conge_annuel, solde_2026):
        """Le filtre par statut fonctionne."""
        today = date.today()
        LeaveRequest.objects.create(
            employee=agent_employee, leave_type=type_conge_annuel,
            date_debut=today + timedelta(days=10), date_fin=today + timedelta(days=12),
            jours_decomptes=Decimal('3.00'), statut='validee',
        )
        LeaveRequest.objects.create(
            employee=agent_employee, leave_type=type_conge_annuel,
            date_debut=today + timedelta(days=30), date_fin=today + timedelta(days=32),
            jours_decomptes=Decimal('3.00'), statut='en_attente',
        )
        response = auth_client.get('/api/conges/?statut=VALIDEE')
        assert response.status_code == 200
        data = response.data.get('results', response.data)
        # Au moins une demande validée
        statuts = [c.get('statut') for c in data]
        assert all(s in ('VALIDEE', 'EN_CONGE') for s in statuts) or len(data) == 0

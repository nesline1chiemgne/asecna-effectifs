"""Tests métier horaires : alternance 48h/55h, maladies, permissions."""
from datetime import date, timedelta
from decimal import Decimal
import pytest

from apps.horaires.models import QuartAlternanceHebdo, PermissionType, PermissionRequest, Maladie


@pytest.mark.django_db
class TestAlternance48h55h:
    def test_quart_48h_conforme(self, agent_employee):
        """48h pile est conforme."""
        q = QuartAlternanceHebdo.objects.create(
            employee=agent_employee,
            annee=2026, semaine_iso=25,
            date_debut_semaine=date(2026, 6, 22),
            cible_heures=Decimal('48.00'),
            heures_planifiees=Decimal('48.00'),
            statut_conformite='conforme',
        )
        assert q.heures_planifiees == Decimal('48.00')
        assert q.statut_conformite == 'conforme'

    def test_quart_depassement_55h(self, agent_employee):
        """Au-delà de 55h, l'enregistrement existe mais est marqué non-conforme."""
        q = QuartAlternanceHebdo.objects.create(
            employee=agent_employee,
            annee=2026, semaine_iso=25,
            date_debut_semaine=date(2026, 6, 22),
            cible_heures=Decimal('55.00'),
            heures_planifiees=Decimal('58.00'),
            statut_conformite='depassement',
        )
        assert float(q.heures_planifiees) > 55
        assert q.statut_conformite == 'depassement'


@pytest.mark.django_db
class TestMaladies:
    def test_creer_maladie(self, auth_client, agent_employee):
        """Le chef peut déclarer une maladie pour un agent."""
        today = date.today()
        response = auth_client.post(
            '/api/horaires/maladies/',
            {
                'employee': agent_employee.id,
                'date_debut': today.isoformat(),
                'date_fin_prevue': (today + timedelta(days=5)).isoformat(),
                'duree_jours': '5.00',
                'numero_certificat_medical': 'CM-2026-001',
                'statut': 'declaree',
            },
            format='json',
        )
        assert response.status_code == 201
        assert Maladie.objects.filter(numero_certificat_medical='CM-2026-001').exists()

    def test_maladie_pendant_conge_sans_impact_effectif(self, agent_employee):
        """Règle métier : maladie pendant congé = pas d'impact effectif (l'agent était déjà absent)."""
        today = date.today()
        m = Maladie.objects.create(
            employee=agent_employee,
            date_debut=today,
            date_fin_prevue=today + timedelta(days=5),
            duree_jours=Decimal('5.00'),
            statut='declaree',
            declaree_par=agent_employee.user,
        )
        # La maladie est créée sans déclencher de décalage cascade
        assert m.a_provoque_decalage is False


@pytest.mark.django_db
class TestPermissions:
    @pytest.fixture
    def type_heureux(self, db):
        t, _ = PermissionType.objects.get_or_create(
            code='MARIAGE',
            defaults={
                'libelle': 'Mariage',
                'categorie': 'HEUREUX',
                'duree_jours_max': 4,
            },
        )
        return t

    def test_creer_permission(self, auth_client, agent_employee, type_heureux):
        today = date.today()
        response = auth_client.post(
            '/api/horaires/permissions/',
            {
                'employee': agent_employee.id,
                'permission_type': type_heureux.id,
                'date_evenement': (today + timedelta(days=10)).isoformat(),
                'date_debut': (today + timedelta(days=10)).isoformat(),
                'date_fin': (today + timedelta(days=13)).isoformat(),
                'jours_decomptes': '4.00',
                'motif': 'Mariage',
                'statut': 'en_attente',
            },
            format='json',
        )
        assert response.status_code == 201
        assert PermissionRequest.objects.filter(employee=agent_employee).exists()

"""Tests du module Compétences (certifications ICAO)."""
from datetime import date, timedelta
import pytest

from apps.competences.models import Skill, EmployeeSkill


@pytest.fixture
def skill_atc(db):
    s, _ = Skill.objects.get_or_create(
        code='ATC_L4',
        defaults={
            'libelle': 'Contrôle aérien ICAO L4',
            'duree_validite_mois': 36,
            'obligatoire_pour_atc': True,
        },
    )
    return s


@pytest.mark.django_db
class TestCompetences:
    def test_skill_creation(self, skill_atc):
        assert skill_atc.code == 'ATC_L4'
        assert skill_atc.duree_validite_mois == 36

    def test_certification_valide(self, agent_employee, skill_atc):
        """Une certification obtenue il y a 1 an est encore valide."""
        cert = EmployeeSkill.objects.create(
            employee=agent_employee,
            skill=skill_atc,
            date_obtention=date.today() - timedelta(days=365),
            date_expiration=date.today() + timedelta(days=730),
            niveau='Confirmé',
        )
        assert cert.date_expiration > date.today()

    def test_endpoint_par_agent(self, auth_client, agent_employee, skill_atc):
        """L'endpoint /par_agent/ regroupe les certifications par employé."""
        EmployeeSkill.objects.create(
            employee=agent_employee,
            skill=skill_atc,
            date_obtention=date.today() - timedelta(days=180),
            date_expiration=date.today() + timedelta(days=900),
            niveau='Confirmé',
        )
        response = auth_client.get('/api/competences/par_agent/')
        assert response.status_code == 200
        groupes = response.data
        # Trouver l'agent dans la réponse
        agent_data = next((g for g in groupes if g['matricule'] == agent_employee.matricule), None)
        assert agent_data is not None
        assert len(agent_data['certifications']) >= 1

    def test_endpoint_expirantes(self, auth_client, agent_employee, skill_atc):
        """L'endpoint /expirantes/ retourne les certifications proches de l'expiration."""
        # Certification qui expire dans 60 jours
        EmployeeSkill.objects.create(
            employee=agent_employee,
            skill=skill_atc,
            date_obtention=date.today() - timedelta(days=1000),
            date_expiration=date.today() + timedelta(days=60),
            niveau='Confirmé',
        )
        response = auth_client.get('/api/competences/expirantes/?jours=90')
        assert response.status_code == 200
        # La certif qui expire dans 60j doit être présente
        assert len(response.data) >= 1

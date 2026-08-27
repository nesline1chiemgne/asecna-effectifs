"""Tests CRUD employés."""
import pytest


@pytest.mark.django_db
class TestEmployees:
    def test_list_requires_auth(self, api_client):
        response = api_client.get('/api/employees/')
        assert response.status_code == 401

    def test_list_employees(self, auth_client, chef_employee, agent_employee):
        response = auth_client.get('/api/employees/')
        assert response.status_code == 200
        data = response.data.get('results', response.data)
        assert len(data) >= 2
        matricules = [e['matricule'] for e in data]
        assert 'CMR-0001' in matricules
        assert 'CMR-0005' in matricules

    def test_employee_has_full_name(self, auth_client, chef_employee):
        response = auth_client.get(f'/api/employees/{chef_employee.id}/')
        assert response.status_code == 200
        assert response.data['nom_complet'] == 'Jean KAMENI'
        assert response.data['matricule'] == 'CMR-0001'

    def test_update_employee_persists(self, auth_client, agent_employee):
        """Régression : la modification d'un employé doit être sauvegardée (bug fix serializer)."""
        response = auth_client.patch(
            f'/api/employees/{agent_employee.id}/',
            {'telephone': '+237 690123456', 'prenom': 'PaulMod'},
            format='json',
        )
        assert response.status_code == 200
        # Vérifier que la modification persiste
        agent_employee.refresh_from_db()
        agent_employee.user.refresh_from_db()
        assert agent_employee.user.telephone == '+237 690123456'
        assert agent_employee.user.prenom == 'PaulMod'

    def test_update_employee_change_regime(self, auth_client, agent_employee):
        """Modifier le régime de travail (bureau → quart)."""
        response = auth_client.patch(
            f'/api/employees/{agent_employee.id}/',
            {'regime_travail': 'QUART'},
            format='json',
        )
        assert response.status_code == 200
        agent_employee.refresh_from_db()
        assert agent_employee.regime_travail == 'QUART'

"""Tests d'authentification (login, profil, JWT)."""
import pytest


@pytest.mark.django_db
class TestAuthentication:
    def test_login_success(self, api_client, chef_user):
        """Le chef d'unité peut se connecter avec ses identifiants."""
        response = api_client.post(
            '/api/auth/login/',
            {'username': 'cmr0001', 'password': 'Test1234!'},
            format='json',
        )
        assert response.status_code == 200
        assert 'access' in response.data
        assert 'refresh' in response.data

    def test_login_wrong_password(self, api_client, chef_user):
        """Connexion refusée avec mauvais mot de passe."""
        response = api_client.post(
            '/api/auth/login/',
            {'username': 'cmr0001', 'password': 'WrongPassword'},
            format='json',
        )
        assert response.status_code == 401

    def test_login_unknown_user(self, api_client):
        """Connexion refusée pour un utilisateur inexistant."""
        response = api_client.post(
            '/api/auth/login/',
            {'username': 'inconnu', 'password': 'test'},
            format='json',
        )
        assert response.status_code == 401

    def test_profile_requires_auth(self, api_client):
        """L'endpoint /me/ refuse les requêtes sans token."""
        response = api_client.get('/api/auth/me/')
        assert response.status_code == 401

    def test_profile_returns_user_data(self, auth_client, chef_user):
        """L'endpoint /me/ retourne le profil de l'utilisateur connecté."""
        response = auth_client.get('/api/auth/me/')
        assert response.status_code == 200
        assert response.data['username'] == 'cmr0001'
        assert response.data['matricule'] == 'CMR-0001'
        assert response.data['role'] == 'CHEF_UNITE'

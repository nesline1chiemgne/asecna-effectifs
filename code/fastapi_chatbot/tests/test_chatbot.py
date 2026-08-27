"""
Tests du microservice FastAPI Chatbot ASECNA.

Ces tests forcent le mode "fallback rules" en désactivant la clé Groq
pour pouvoir tester sans dépendre du service externe.
"""
import os
# Forcer le mode fallback AVANT l'import de l'app
os.environ['GROQ_API_KEY'] = ''

from fastapi.testclient import TestClient
import pytest
import main  # le module main.py de l'app FastAPI

# On crée un client de test
client = TestClient(main.app)

# Force la clé vide pour les tests fallback
main.GROQ_API_KEY = ''


class TestHealth:
    def test_health_endpoint(self):
        """Le endpoint /health doit retourner status=ok."""
        r = client.get('/health')
        assert r.status_code == 200
        data = r.json()
        assert data['status'] == 'ok'
        assert data['service'] == 'fastapi_chatbot_asecna'

    def test_root_endpoint(self):
        """La racine retourne les infos du service."""
        r = client.get('/')
        assert r.status_code == 200
        data = r.json()
        assert 'ASECNA' in data['service']
        assert data['docs'] == '/docs'


class TestChatFallback:
    """Tests du moteur de règles locales (fallback)."""

    def test_chat_bonjour(self):
        r = client.post('/api/chat', json={'message': 'Bonjour', 'user_name': 'chef'})
        assert r.status_code == 200
        data = r.json()
        assert data['moteur'] == 'regles_locales'
        assert 'Bonjour' in data['response']
        assert 'chef' in data['response']

    def test_chat_aide(self):
        r = client.post('/api/chat', json={'message': 'aide', 'user_name': 'chef'})
        assert r.status_code == 200
        data = r.json()
        assert data['moteur'] == 'regles_locales'

    def test_chat_alternance(self):
        r = client.post('/api/chat', json={'message': 'Explique la regle 48h/55h'})
        assert r.status_code == 200
        data = r.json()
        assert '48h' in data['response'] or '55h' in data['response']

    def test_chat_coulissement(self):
        r = client.post('/api/chat', json={'message': "C'est quoi le coulissement ?"})
        assert r.status_code == 200
        data = r.json()
        assert 'coulissement' in data['response'].lower() or 'decalage' in data['response'].lower()

    def test_chat_maladie_distinction(self):
        """La logique métier est correcte : maladie pendant congé ≠ maladie en service."""
        r = client.post('/api/chat', json={'message': 'maladie pendant un conge avec decalage'})
        assert r.status_code == 200
        data = r.json()
        # Réponse doit mentionner suspension et restitution
        assert 'suspend' in data['response'].lower() or 'restitu' in data['response'].lower()

    def test_chat_empty_message_refused(self):
        """Un message vide est refusé par pydantic."""
        r = client.post('/api/chat', json={'message': '', 'user_name': 'chef'})
        assert r.status_code == 422  # Validation error

"""
Fixtures pytest partagées pour les tests ASECNA Effectifs.
"""
from datetime import date, timedelta
from decimal import Decimal
import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.authentication.models import User
from apps.employees.models import Employee, CategoriePro
from apps.organisation.models import Agence, Unite, Representation


# ====================================================================
# Fixtures de base (organisation, utilisateurs, employés)
# ====================================================================

@pytest.fixture
def representation(db):
    rep, _ = Representation.objects.get_or_create(
        code='CMR',
        defaults={'nom': 'Représentation Cameroun', 'pays': 'Cameroun'},
    )
    return rep


@pytest.fixture
def agence(db, representation):
    ag, _ = Agence.objects.get_or_create(
        code='DLA',
        defaults={'nom': 'Agence Douala', 'representation': representation, 'ville': 'Douala'},
    )
    return ag


@pytest.fixture
def unite(db, agence):
    u, _ = Unite.objects.get_or_create(
        code='CNS-DLA-01',
        defaults={
            'nom': 'Unité CNS Douala',
            'agence': agence,
            'effectif_minimum': 3,
            'is_active': True,
        },
    )
    return u


@pytest.fixture
def categorie_bureau(db):
    c, _ = CategoriePro.objects.get_or_create(
        code='BUREAU_SENIOR',
        defaults={'libelle': 'Bureau senior'},
    )
    return c


@pytest.fixture
def chef_user(db):
    """Chef d'unité connecté pour les tests authentifiés."""
    user, _ = User.objects.get_or_create(
        username='cmr0001',
        defaults={
            'email': 'jean.kameni@asecna.cm',
            'nom': 'KAMENI',
            'prenom': 'Jean',
            'matricule': 'CMR-0001',
            'role': 'CHEF_UNITE',
        },
    )
    user.set_password('Test1234!')
    user.save()
    return user


@pytest.fixture
def chef_employee(db, chef_user, unite, categorie_bureau):
    emp, _ = Employee.objects.get_or_create(
        user=chef_user,
        defaults={
            'unite': unite,
            'categorie': categorie_bureau,
            'matricule': 'CMR-0001',
            'date_embauche': date(2015, 5, 4),
            'regime_travail': 'BUREAU',
        },
    )
    unite.chef_unite = chef_user
    unite.save()
    return emp


@pytest.fixture
def agent_employee(db, unite, categorie_bureau, chef_employee):
    """Un agent classique pour les tests. Dépend de chef_employee pour s'assurer
    que l'unité a un chef_unite défini (requis pour detecter_conflits)."""
    user = User.objects.create(
        username='cmr0005',
        email='paul.test@asecna.cm',
        nom='TEST',
        prenom='Paul',
        matricule='CMR-0005',
        role='EMPLOYE',
    )
    user.set_password('Test1234!')
    user.save()
    emp = Employee.objects.create(
        user=user,
        unite=unite,
        categorie=categorie_bureau,
        matricule='CMR-0005',
        date_embauche=date(2020, 1, 15),
        regime_travail='BUREAU',
    )
    return emp


# ====================================================================
# Clients API
# ====================================================================

@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, chef_user):
    """API client authentifié en tant que chef d'unité."""
    refresh = RefreshToken.for_user(chef_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


# ====================================================================
# Fixtures conges (partagees entre tous les tests)
# ====================================================================

@pytest.fixture
def type_conge_annuel(db):
    from apps.conges.models import LeaveType
    lt, _ = LeaveType.objects.get_or_create(
        code='ANN',
        defaults={
            'libelle': 'Congé annuel',
            'max_jours_annee': 30,
            'decompte_jours_ouvres': True,
        },
    )
    return lt


@pytest.fixture
def solde_2026(db, type_conge_annuel, agent_employee):
    from apps.conges.models import LeaveBalance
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

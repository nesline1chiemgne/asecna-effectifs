"""
Commande Django : python manage.py seed_asecna
Cree les donnees de demonstration validees avec l'encadreur professionnel :
  - 1 Representation Cameroun
  - 1 Agence Aerodrome Douala
  - 1 Unite operationnelle CNS-DLA-01
  - 9 collaborateurs (1 chef + 7 bureau + 2 quart) avec comptes utilisateur

Utilisation :
    python manage.py seed_asecna           # cree tout
    python manage.py seed_asecna --reset   # supprime puis recree
"""
from datetime import date
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.authentication.models import User
from apps.organisation.models import Representation, Agence, Unite
from apps.employees.models import Employee, CategoriePro


# ─── Donnees source (validees encadreur le 12/06/2026) ──────────────────────
# Dates de naissance entre 1986 et 2000 (26 a 40 ans en 2026)
# Dates d embauche entre 2015 et 2024 (entre 1 et 11 ans d anciennete)
COLLABORATEURS = [
    # (matricule, prenom, nom, role, poste, date_naissance, date_embauche, telephone)
    # 1 chef + 6 bureau senior + 1 bureau junior (regime BUREAU) = 8 personnes bureau
    ("CMR-0001", "Jean",     "KAMENI",   "CHEF_UNITE", "Chef d'unite CNS",          date(1986, 3,12), date(2022, 5, 4), "+237 690000001"),
    ("CMR-0002", "Pauline",  "BIYA",     "EMPLOYE",    "Charge de coordination",    date(1990, 7,22), date(2023, 9, 1), "+237 690000002"),
    ("CMR-0003", "Alain",    "NGONO",    "EMPLOYE",    "Charge des operations",     date(1992,11, 5), date(2024, 4,12), "+237 690000003"),
    ("CMR-0004", "Sandrine", "TCHIO",    "EMPLOYE",    "Charge de la qualite",      date(1994, 1,30), date(2024, 8,20), "+237 690000004"),
    ("CMR-0005", "Marc",     "FOKA",     "EMPLOYE",    "Charge de la securite",     date(1989, 6,14), date(2023, 3, 5), "+237 690000005"),
    ("CMR-0006", "Aline",    "NKOMO",    "EMPLOYE",    "Charge de la maintenance",  date(1996, 9,18), date(2025, 1,10), "+237 690000006"),
    ("CMR-0007", "Eric",     "MBALLA",   "EMPLOYE",    "Charge des etudes",         date(1995, 2,25), date(2024, 7,15), "+237 690000007"),
    # 2 agents de quart (regime QUART) - plus jeunes
    ("CMR-0008", "Vincent",  "MOUKAM",   "EMPLOYE",    "Technicien CNS de quart",   date(1998,10, 8), date(2025, 2, 1), "+237 690000008"),
    ("CMR-0009", "Roger",    "OWONA",    "EMPLOYE",    "Technicien CNS de quart",   date(2000, 4,17), date(2025,10,15), "+237 690000009"),
]


class Command(BaseCommand):
    help = "Cree les donnees de demonstration : 1 unite + 9 collaborateurs ASECNA"

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Supprime les donnees existantes avant de recreer',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write(self.style.WARNING("Nettoyage des donnees existantes..."))
            Employee.objects.all().delete()
            User.objects.filter(matricule__startswith="CMR-").delete()
            Unite.objects.filter(code="CNS-DLA-01").delete()
            Agence.objects.filter(code="DLA").delete()
            Representation.objects.filter(code="CMR").delete()
            CategoriePro.objects.filter(code="B").delete()

        # ─── 1. Categorie professionnelle ──────────────────────────────────
        categorie_b, _ = CategoriePro.objects.get_or_create(
            code="B",
            defaults={
                "libelle": "Categorie B - Cadres et techniciens superieurs",
                "description": "Categorie professionnelle ASECNA - Cadres techniques",
            },
        )
        self.stdout.write(self.style.SUCCESS(f"✓ Categorie : {categorie_b}"))

        # ─── 2. Representation Cameroun ────────────────────────────────────
        representation, _ = Representation.objects.get_or_create(
            code="CMR",
            defaults={
                "nom": "Representation Nationale ASECNA Cameroun",
                "pays": "Cameroun",
            },
        )
        self.stdout.write(self.style.SUCCESS(f"✓ Representation : {representation}"))

        # ─── 3. Agence Aerodrome Douala ────────────────────────────────────
        agence, _ = Agence.objects.get_or_create(
            code="DLA",
            representation=representation,
            defaults={
                "nom": "Aerodrome International de Douala",
                "type_agence": "aerodrome",
                "ville": "Douala",
            },
        )
        self.stdout.write(self.style.SUCCESS(f"✓ Agence : {agence}"))

        # ─── 4. Unite CNS-DLA-01 ────────────────────────────────────────────
        unite, _ = Unite.objects.get_or_create(
            code="CNS-DLA-01",
            agence=agence,
            defaults={
                "nom": "Unite CNS Douala (perimetre projet)",
                "effectif_cible": 9,
                "effectif_minimum": 3,
                "horaires_type": "quart_3x8",
            },
        )
        self.stdout.write(self.style.SUCCESS(f"✓ Unite : {unite}"))

        # ─── 5. 9 collaborateurs ────────────────────────────────────────────
        crees = 0
        chef_user = None
        for matricule, prenom, nom, role, poste, date_naissance, date_embauche, tel in COLLABORATEURS:
            username = matricule.lower().replace("-", "")  # ex: cmr0001

            user, created = User.objects.get_or_create(
                matricule=matricule,
                defaults={
                    "username": username,
                    "email": f"{prenom.lower()}.{nom.lower()}@asecna.cm",
                    "first_name": prenom,
                    "last_name": nom,
                    "prenom": prenom,
                    "nom": nom,
                    "role": role,
                    "telephone": tel,
                    "is_active": True,
                },
            )
            if created:
                user.set_password("Asecna2026!")  # mot de passe demo
                user.save()

            # Regime de travail : CMR-0008 et CMR-0009 sont les agents de quart
            regime = 'QUART' if matricule in ('CMR-0008', 'CMR-0009') else 'BUREAU'

            emp, emp_created = Employee.objects.get_or_create(
                user=user,
                defaults={
                    "unite": unite,
                    "categorie": categorie_b,
                    "matricule": matricule,
                    "date_embauche": date_embauche,
                    "date_naissance": date_naissance,
                    "regime_travail": regime,
                },
            )
            # Si l'employee existe deja, on met a jour son regime
            if not emp_created and emp.regime_travail != regime:
                emp.regime_travail = regime
                emp.save()

            if role == "CHEF_UNITE":
                chef_user = user

            crees += 1
            symbol = "👔" if role == "CHEF_UNITE" else "👤"
            self.stdout.write(f"  {symbol} {matricule} - {prenom} {nom} - {poste}")

        # Affecter le chef d'unite
        if chef_user:
            unite.chef_unite = chef_user
            unite.save()
            self.stdout.write(self.style.SUCCESS(
                f"✓ Chef d'unite designe : {chef_user.nom_complet}"
            ))

        # ─── Resume ─────────────────────────────────────────────────────────
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("═══════════════════════════════════════════"))
        self.stdout.write(self.style.SUCCESS(f"   {crees} collaborateurs crees avec succes"))
        self.stdout.write(self.style.SUCCESS("═══════════════════════════════════════════"))
        self.stdout.write("")
        self.stdout.write("Identifiants de demo (tous les comptes) :")
        self.stdout.write(f"  Mot de passe : Asecna2026!")
        self.stdout.write(f"  Username     : matricule en minuscule sans tiret")
        self.stdout.write(f"                 ex: cmr0001 (chef d'unite KAMENI)")
        self.stdout.write("")
        self.stdout.write("Acces administration :")
        self.stdout.write("  http://127.0.0.1:8000/admin/")

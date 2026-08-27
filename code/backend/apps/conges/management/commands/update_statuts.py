"""Commande de mise a jour periodique des statuts des conges et maladies.

A executer par un cron (ou celery-beat en production) pour materialiser en
base de donnees le statut reel des conges et maladies, ce qui garantit
la coherence des rapports, exports et filtres SQL.

    python manage.py update_statuts

Cette commande ne remplace PAS le calcul dynamique dans les serializers
(qui reste la source de verite au moment de l'affichage), mais elle
synchronise la colonne `statut` en BDD pour :
  - les requetes SQL brutes
  - les exports Excel/PDF
  - les tableaux de bord agrege
  - la coherence des logs et audits
"""
from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.conges.models import LeaveRequest


class Command(BaseCommand):
    help = "Materialise en base les statuts effectifs des conges et maladies."

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Affiche les changements sans les persister',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        today = date.today()
        self.stdout.write(f"Mise a jour des statuts au {today.isoformat()}")

        # ============ CONGES ============
        # validee + date_debut <= today <= date_fin  -> en_cours
        # (validee ou en_cours) + date_fin < today   -> terminee
        transitions_conge = {
            'validee_to_en_cours': 0,
            'to_terminee': 0,
        }

        with transaction.atomic():
            # 1) validee -> en_cours quand on entre dans la periode
            qs_start = LeaveRequest.objects.filter(
                statut='validee',
                date_debut__lte=today,
                date_fin__gte=today,
            )
            transitions_conge['validee_to_en_cours'] = qs_start.count()
            if not dry_run:
                qs_start.update(statut='en_cours')

            # 2) en_cours ou validee -> terminee quand date_fin est passee
            qs_end = LeaveRequest.objects.filter(
                statut__in=['validee', 'en_cours'],
                date_fin__lt=today,
            )
            transitions_conge['to_terminee'] = qs_end.count()
            if not dry_run:
                qs_end.update(statut='terminee')

        self.stdout.write(self.style.SUCCESS(
            f"  Conges validee -> en_cours : {transitions_conge['validee_to_en_cours']}"
        ))
        self.stdout.write(self.style.SUCCESS(
            f"  Conges -> terminee         : {transitions_conge['to_terminee']}"
        ))

        # ============ MALADIES ============
        try:
            from apps.horaires.models import Maladie
        except ImportError:
            Maladie = None

        if Maladie is not None:
            transitions_maladie = {'declaree_to_en_cours': 0, 'to_terminee': 0}
            with transaction.atomic():
                qs_start = Maladie.objects.filter(
                    statut='declaree',
                    date_debut__lte=today,
                )
                transitions_maladie['declaree_to_en_cours'] = qs_start.count()
                if not dry_run:
                    qs_start.update(statut='en_cours')

                # Maladie terminee : date_fin_reelle renseignee OU date_fin_prevue < today
                qs_end_reelle = Maladie.objects.filter(
                    statut__in=['declaree', 'en_cours'],
                    date_fin_reelle__isnull=False,
                    date_fin_reelle__lt=today,
                )
                qs_end_prevue = Maladie.objects.filter(
                    statut__in=['declaree', 'en_cours'],
                    date_fin_reelle__isnull=True,
                    date_fin_prevue__lt=today,
                )
                transitions_maladie['to_terminee'] = (
                    qs_end_reelle.count() + qs_end_prevue.count()
                )
                if not dry_run:
                    qs_end_reelle.update(statut='terminee')
                    qs_end_prevue.update(statut='terminee')

            self.stdout.write(self.style.SUCCESS(
                f"  Maladies declaree -> en_cours : {transitions_maladie['declaree_to_en_cours']}"
            ))
            self.stdout.write(self.style.SUCCESS(
                f"  Maladies -> terminee          : {transitions_maladie['to_terminee']}"
            ))

        # ============ MISSIONS ============
        try:
            from apps.missions.models import Mission
        except ImportError:
            Mission = None

        if Mission is not None:
            transitions_mission = {'validee_to_en_cours': 0, 'to_terminee': 0}
            with transaction.atomic():
                qs_start = Mission.objects.filter(
                    statut='validee',
                    date_debut__lte=today,
                    date_fin__gte=today,
                )
                transitions_mission['validee_to_en_cours'] = qs_start.count()
                if not dry_run:
                    qs_start.update(statut='en_cours')

                qs_end = Mission.objects.filter(
                    statut__in=['validee', 'en_cours'],
                    date_fin__lt=today,
                )
                transitions_mission['to_terminee'] = qs_end.count()
                if not dry_run:
                    qs_end.update(statut='terminee')

            self.stdout.write(self.style.SUCCESS(
                f"  Missions validee -> en_cours : {transitions_mission['validee_to_en_cours']}"
            ))
            self.stdout.write(self.style.SUCCESS(
                f"  Missions -> terminee         : {transitions_mission['to_terminee']}"
            ))

        if dry_run:
            self.stdout.write(self.style.WARNING(
                "\nDRY-RUN : aucune modification persistee. Relancez sans --dry-run pour appliquer."
            ))
        else:
            self.stdout.write(self.style.SUCCESS("\nMise a jour terminee."))

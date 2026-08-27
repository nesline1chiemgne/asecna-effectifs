"""
Commande : python manage.py seed_demo
Cree des donnees riches pour la demonstration de soutenance :
  - Types de conge et soldes
  - 5 demandes de conge (statuts varies)
  - 3 missions (statuts varies)
  - 1 maladie en cours
  - 1 permission validee
  - 1 conflit d effectif + proposition de coulissement
"""
from datetime import date, timedelta, datetime
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.authentication.models import User
from apps.employees.models import Employee
from apps.organisation.models import Unite
from apps.conges.models import LeaveType, LeaveRequest, LeaveBalance
from apps.missions.models import Mission
from apps.coulissement.models import ConflitEffectif, PropositionCoulissement
from apps.horaires.models import (
    PermissionType, PermissionRequest, Maladie,
    QuartAlternanceHebdo, RappelProactifIA,
)
from apps.competences.models import Skill, EmployeeSkill


class Command(BaseCommand):
    help = "Seed donnees de demonstration : conges, missions, maladie, coulissement"

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        # Nettoyage systematique pour eviter d'accumuler des doublons
        # a chaque relance du seed (ex : plusieurs demandes annuelles pour
        # le meme agent qui apparaissent dans la liste 'Tous').
        self.stdout.write(self.style.WARNING(
            "Nettoyage automatique des donnees de demo..."))
        LeaveRequest.objects.all().delete()
        LeaveBalance.objects.all().delete()
        Mission.objects.all().delete()
        Maladie.objects.all().delete()
        PermissionRequest.objects.all().delete()
        PropositionCoulissement.objects.all().delete()
        ConflitEffectif.objects.all().delete()
        QuartAlternanceHebdo.objects.all().delete()
        RappelProactifIA.objects.all().delete()

        today = date.today()
        chef = User.objects.filter(matricule="CMR-0001").first()
        if not chef:
            self.stdout.write(self.style.ERROR("Lancez d abord 'python manage.py seed_asecna'"))
            return

        employees = list(Employee.objects.all().order_by('matricule'))
        if len(employees) < 9:
            self.stdout.write(self.style.ERROR("Il faut 9 employes (lancez seed_asecna d abord)"))
            return

        # mapping matricule -> employee
        emp = {e.matricule: e for e in employees}
        unite = employees[0].unite

        # ─── 1. Type de conge ANN si pas existant ─────────────────────────
        conge_ann, _ = LeaveType.objects.get_or_create(
            code='ANN',
            defaults={'libelle': 'Conge annuel', 'max_jours_annee': 30,
                      'decompte_jours_ouvres': True},
        )
        self.stdout.write(self.style.SUCCESS("✓ Type de conge ANN"))

        # ─── 2. Soldes de conge pour 2026 ─────────────────────────────────
        for e in employees:
            LeaveBalance.objects.update_or_create(
                employee=e, leave_type=conge_ann, annee=2026,
                defaults={
                    'solde_acquis': Decimal('30.00'),
                    'solde_pris': Decimal('0.00'),
                    'solde_restant': Decimal('30.00'),
                },
            )
        self.stdout.write(self.style.SUCCESS("✓ 9 soldes de conge 2026 (30 jours chacun)"))

        # ─── 3. Planning annuel des conges (1 conge de 30j par agent) ─────
        # REGLE ASECNA : 30 jours obligatoires en un seul bloc par an et par agent.
        # Le chef d'unite planifie donc UN conge par agent, etale sur l'annee,
        # pour garantir en permanence l'effectif minimum requis.
        # Ordonnancement : 1 agent par mois (janvier a septembre pour les 9 agents),
        # donc au maximum 1 agent absent a la fois -> effectif minimum toujours respecte.
        import datetime as _dt
        annee = today.year
        # Chaque agent recoit un slot mensuel fixe
        planning_annuel = [
            # (matricule, mois_debut, statut_final)
            ("CMR-0001", 1,  'terminee'),   # Chef Jean KAMENI - Janvier (deja pris)
            ("CMR-0002", 9,  'en_attente'), # Pauline BIYA - Septembre (demande a valider)
            ("CMR-0003", 8,  'en_cours'),   # Alain NGONO - Aout (en cours)
            ("CMR-0004", 3,  'terminee'),   # Aline NKOMO - Mars (deja pris)
            ("CMR-0005", 11, 'validee'),    # Marc FOKA - Novembre (planifie)
            ("CMR-0006", 7,  'terminee'),   # Eric MBALLA - Juillet (deja pris)
            ("CMR-0007", 2,  'terminee'),   # cmr0007 - Fevrier (deja pris)
            ("CMR-0008", 10, 'validee'),    # cmr0008 - Octobre (planifie)
            ("CMR-0009", 12, 'validee'),    # cmr0009 - Decembre (planifie)
        ]
        conges_seed = []
        for mat, mois, statut in planning_annuel:
            try:
                debut = _dt.date(annee, mois, 1)
            except ValueError:
                continue
            fin = debut + timedelta(days=29)
            motif = f"Conge annuel {annee} planifie ({debut.strftime('%B')})"
            conges_seed.append((mat, debut, fin, 30, statut, motif))
        for mat, deb, fin, jours, statut, motif in conges_seed:
            lr = LeaveRequest.objects.create(
                employee=emp[mat],
                leave_type=conge_ann,
                date_debut=deb,
                date_fin=fin,
                jours_decomptes=Decimal(str(jours)),
                motif=motif,
                statut=statut,
            )
            if statut == 'validee':
                lr.valide_par = chef
                lr.date_validation = timezone.now()
                lr.save()
                # Mettre a jour le solde : deduire les jours pris
                try:
                    bal = LeaveBalance.objects.get(
                        employee=lr.employee,
                        leave_type=lr.leave_type,
                        annee=lr.date_debut.year,
                    )
                    bal.solde_pris = (bal.solde_pris or Decimal('0')) + lr.jours_decomptes
                    bal.solde_restant = (bal.solde_acquis or Decimal('30')) - bal.solde_pris
                    bal.save()
                except LeaveBalance.DoesNotExist:
                    pass
            elif statut == 'refusee':
                lr.motif_refus = "Effectif insuffisant a cette periode"
                lr.valide_par = chef
                lr.date_validation = timezone.now()
                lr.save()
        self.stdout.write(self.style.SUCCESS("✓ 5 demandes de conge (statuts varies)"))

        # ─── 4. Missions (toutes validées car le chef décide) ──────────────
        missions_seed = [
            # Mission qui commence dans 2 jours -> declenchera RAPPEL_MISSION_DEBUT
            ("CMR-0008", "Maintenance equipement CNS", "Yaounde",
             today + timedelta(days=2), today + timedelta(days=5), 'validee', Decimal('250000')),
            # Mission en cours qui finit aujourd hui -> declenchera MISSION_TERMINE
            ("CMR-0009", "Audit qualite radar", "Garoua",
             today - timedelta(days=4), today, 'en_cours', Decimal('420000')),
            # Mission future normale
            ("CMR-0004", "Formation OACI", "Dakar",
             today + timedelta(days=30), today + timedelta(days=37), 'validee', Decimal('850000')),
        ]
        for mat, motif, lieu, deb, fin, statut, cout in missions_seed:
            Mission.objects.create(
                employee=emp[mat],
                unite=unite,
                motif=motif,
                lieu=lieu,
                date_debut=deb,
                date_fin=fin,
                statut=statut,
                demande_par=chef,
                cout_estime=cout,
            )
        self.stdout.write(self.style.SUCCESS("✓ 3 missions"))

        # ─── 5. Maladie en cours (suspendant un conge) ─────────────────────
        # CMR-0003 (Alain NGONO) est en conge valide → simulons une maladie
        conge_ngono = LeaveRequest.objects.filter(
            employee__matricule='CMR-0003', statut='validee'
        ).first()

        # Maladie en cours AUJOURD'HUI pour CMR-0005 (Marc FOKA) qui finit dans 2 jours
        # -> declenche RAPPEL_MALADIE_FIN
        maladie = Maladie.objects.create(
            employee=emp['CMR-0005'],
            date_debut=today - timedelta(days=2),
            date_fin_prevue=today + timedelta(days=2),
            duree_jours=Decimal('5.00'),
            numero_certificat_medical='CM-2026-0142',
            medecin_emetteur='Dr KOUM (Hopital Laquintinie)',
            statut='en_cours',
            declaree_par=chef,
            notes="Paludisme. Declaration par l'agent via l'application mobile.",
        )
        self.stdout.write(self.style.SUCCESS("✓ 1 maladie en cours (Marc FOKA, fin dans 2j)"))

        # ─── 5bis. Types de permission (si pas deja en base) ──────────────
        types_perm = [
            ('PERM_MARIAGE', 'Mariage', 'HEUREUX', 4),
            ('PERM_NAISSANCE', 'Naissance enfant', 'HEUREUX', 3),
            ('PERM_BAPTEME', 'Bapteme enfant', 'HEUREUX', 1),
            ('PERM_DECES_CONJOINT', 'Deces conjoint/enfant', 'MALHEUREUX', 5),
            ('PERM_DECES_PARENT', 'Deces parent/frere/soeur', 'MALHEUREUX', 3),
            ('PERM_DECES_GP', 'Deces grand-parent', 'MALHEUREUX', 2),
            ('PERM_HOSPI', 'Hospitalisation enfant', 'MALHEUREUX', 3),
        ]
        for code, libelle, categorie, duree in types_perm:
            PermissionType.objects.update_or_create(
                code=code,
                defaults={'libelle': libelle, 'categorie': categorie, 'duree_jours_max': duree},
            )
        self.stdout.write(self.style.SUCCESS(f"✓ {len(types_perm)} types de permission"))

        # ─── 6. Permission heureuse ───────────────────────────────────────
        perm_mariage = PermissionType.objects.filter(code='PERM_MARIAGE').first()
        if perm_mariage:
            PermissionRequest.objects.create(
                employee=emp['CMR-0006'],
                permission_type=perm_mariage,
                date_evenement=today + timedelta(days=25),
                date_debut=today + timedelta(days=23),
                date_fin=today + timedelta(days=27),
                jours_decomptes=Decimal('4.00'),
                motif="Mariage civil et religieux",
                statut='validee',
                valide_par=chef,
                date_validation=timezone.now(),
            )
            self.stdout.write(self.style.SUCCESS("✓ 1 permission mariage (NKOMO)"))

        # Permission heureuse : naissance (en attente)
        perm_naissance = PermissionType.objects.filter(code='PERM_NAISSANCE').first()
        if perm_naissance:
            PermissionRequest.objects.create(
                employee=emp['CMR-0002'],
                permission_type=perm_naissance,
                date_evenement=today + timedelta(days=12),
                date_debut=today + timedelta(days=12),
                date_fin=today + timedelta(days=14),
                jours_decomptes=Decimal('3.00'),
                motif="Naissance d'un enfant",
                statut='en_attente',
            )
            self.stdout.write(self.style.SUCCESS("✓ 1 permission naissance en attente (BIYA)"))

        # Permission malheureuse : deces parent (validee, en cours aujourd hui)
        perm_deces = PermissionType.objects.filter(code='PERM_DECES_PARENT').first()
        if perm_deces:
            PermissionRequest.objects.create(
                employee=emp['CMR-0008'],
                permission_type=perm_deces,
                date_evenement=today - timedelta(days=1),
                date_debut=today - timedelta(days=1),
                date_fin=today + timedelta(days=1),
                jours_decomptes=Decimal('3.00'),
                motif="Deces du pere - obseques au village",
                statut='validee',
                valide_par=chef,
                date_validation=timezone.now(),
            )
            self.stdout.write(self.style.SUCCESS("✓ 1 permission deces validee (MOUKAM)"))

        # ─── 7. Aucun conflit demo (le planning annuel est ordonnance
        #      pour respecter en permanence l'effectif minimum). Un conflit
        #      reel sera detecte automatiquement si une NOUVELLE demande venait
        #      chevaucher les periodes deja planifiees. ────────────────────
        pass

        # ─── 8. Suivi alternance 48h/55h pour les 2 agents de quart ───────
        import datetime as dt
        for matricule, semaines in [
            ('CMR-0008', [(48.0, 'conforme'), (55.0, 'conforme'), (48.0, 'conforme')]),
            ('CMR-0009', [(55.0, 'conforme'), (48.0, 'conforme'), (56.0, 'depassement')]),
        ]:
            for i, (cible, statut) in enumerate(semaines):
                lundi = today - timedelta(days=today.weekday() + (7 * (2 - i)))
                annee, sem, _ = lundi.isocalendar()
                QuartAlternanceHebdo.objects.update_or_create(
                    employee=emp[matricule],
                    annee=annee,
                    semaine_iso=sem,
                    defaults={
                        'date_debut_semaine': lundi,
                        'cible_heures': Decimal(str(cible)),
                        'heures_planifiees': Decimal(str(cible)),
                        'heures_realisees': Decimal(str(cible)),
                        'statut_conformite': statut,
                        'alerte_envoyee': statut != 'conforme',
                    },
                )
        self.stdout.write(self.style.SUCCESS("✓ Suivi alternance 48h/55h (6 semaines)"))

        # ─── 9. Rappels proactifs IA ──────────────────────────────────────
        rappels_seed = [
            ('depassement_55h_imminent', "Depassement 55h imminent",
             "M. OWONA a deja cumule 54h cette semaine.", 'CMR-0009'),
            ('conge_demarre', "Conge demarre demain",
             "Mme TCHIO commence son conge demain pour 7 jours.", 'CMR-0004'),
            ('sous_effectif_imminent', "Sous-effectif previsionnel",
             "Effectif present prevu a 2 personnes le 25/06.", None),
            ('certificat_medical_a_recevoir', "Certificat medical attendu",
             "Le certificat de M. NGONO doit etre remis sous 48h.", 'CMR-0003'),
        ]
        for type_r, titre, msg, mat in rappels_seed:
            RappelProactifIA.objects.create(
                destinataire=chef,
                type_rappel=type_r,
                titre=titre,
                message=msg,
                employee_concerne=emp[mat] if mat else None,
                date_evenement=timezone.now(),
                canal='in_app',
                statut='a_envoyer',
            )
        self.stdout.write(self.style.SUCCESS("✓ 4 rappels proactifs IA"))

        # ─── 10. Compétences ICAO + certifications par employé ─────────────
        skills_seed = [
            ('ATC_L4', "Contrôle aérien - Niveau ICAO L4", 36, True),
            ('ATC_L5', "Contrôle aérien - Niveau ICAO L5", 36, True),
            ('CNS_RADAR', "Maintenance radar de surveillance", 24, False),
            ('CNS_TELECOM', "Maintenance télécommunications aéronautiques", 24, False),
            ('SAFETY_MGMT', "Management de la sécurité (SMS)", 60, False),
            ('FIRST_AID', "Premiers secours en zone aéroportuaire", 24, True),
            ('METEO_OBS', "Observation et prévision météorologique", 36, False),
            ('ENGLISH_PRO', "Anglais aéronautique professionnel", 48, True),
        ]
        skills_map = {}
        for code, libelle, duree, oblig in skills_seed:
            s, _ = Skill.objects.update_or_create(
                code=code,
                defaults={
                    'libelle': libelle,
                    'duree_validite_mois': duree,
                    'obligatoire_pour_atc': oblig,
                },
            )
            skills_map[code] = s
        self.stdout.write(self.style.SUCCESS(f"✓ {len(skills_map)} compétences au catalogue"))

        # Certifications par employé (avec dates variées pour avoir des statuts différents)
        EmployeeSkill.objects.all().delete()
        certifs = [
            # (matricule, code_skill, mois_depuis_obtention, niveau)
            ('CMR-0001', 'ATC_L5', 24, 'Expert'),
            ('CMR-0001', 'SAFETY_MGMT', 12, 'Avancé'),
            ('CMR-0001', 'ENGLISH_PRO', 18, 'C1'),
            ('CMR-0002', 'ATC_L4', 30, 'Confirmé'),  # expire bientôt
            ('CMR-0002', 'FIRST_AID', 6, 'Niveau 1'),
            ('CMR-0003', 'CNS_RADAR', 18, 'Confirmé'),
            ('CMR-0003', 'METEO_OBS', 22, 'Intermédiaire'),
            ('CMR-0004', 'ATC_L4', 35, 'Confirmé'),  # déjà expiré
            ('CMR-0004', 'ENGLISH_PRO', 12, 'B2'),
            ('CMR-0005', 'CNS_TELECOM', 8, 'Avancé'),
            ('CMR-0005', 'FIRST_AID', 20, 'Niveau 2'),
            ('CMR-0006', 'ATC_L4', 6, 'Confirmé'),
            ('CMR-0006', 'SAFETY_MGMT', 24, 'Intermédiaire'),
            ('CMR-0007', 'CNS_RADAR', 14, 'Confirmé'),
            ('CMR-0008', 'ATC_L5', 9, 'Avancé'),
            ('CMR-0008', 'ENGLISH_PRO', 36, 'C1'),  # expire bientôt
            ('CMR-0009', 'CNS_TELECOM', 16, 'Confirmé'),
            ('CMR-0009', 'METEO_OBS', 10, 'Intermédiaire'),
        ]
        # On force aussi une certif qui expire dans EXACTEMENT 7 jours pour declencher rappel
        certifs.append(('CMR-0006', 'FIRST_AID', 23, 'Niveau 2'))  # 24 - 23 = ~1 mois reste mais on force apres

        count_certifs = 0
        for mat, code, mois, niveau in certifs:
            if mat not in emp or code not in skills_map:
                continue
            skill = skills_map[code]
            date_obtention = today - timedelta(days=int(mois * 30.5))
            date_expiration = None
            if skill.duree_validite_mois:
                date_expiration = date_obtention + timedelta(days=int(skill.duree_validite_mois * 30.5))
            EmployeeSkill.objects.create(
                employee=emp[mat],
                skill=skill,
                date_obtention=date_obtention,
                date_expiration=date_expiration,
                niveau=niveau,
            )
            count_certifs += 1
        self.stdout.write(self.style.SUCCESS(f"✓ {count_certifs} certifications attribuées"))

        # Forcer une certification qui expire dans EXACTEMENT 7 jours pour declencher rappel
        first_aid = skills_map.get('FIRST_AID')
        if first_aid:
            EmployeeSkill.objects.filter(employee=emp['CMR-0004'], skill=first_aid).delete()
            EmployeeSkill.objects.create(
                employee=emp['CMR-0004'],
                skill=first_aid,
                date_obtention=today - timedelta(days=730),  # obtenue il y a 2 ans
                date_expiration=today + timedelta(days=7),  # expire dans 7 jours
                niveau='Niveau 1',
            )
            self.stdout.write(self.style.SUCCESS("✓ Certification FIRST_AID de CMR-0004 expire dans 7 jours"))

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("════════════════════════════════════"))
        self.stdout.write(self.style.SUCCESS("  Donnees de demo creees avec succes"))
        self.stdout.write(self.style.SUCCESS("════════════════════════════════════"))

"""Sequence Demander un conge - reflet exact de l'application.
Ref vers diagramme d'auth. Verification a chaque action.
Erreurs affichees exactement comme dans l'app (chevauchement, dates invalides,
solde insuffisant, deja un conge annuel).
"""
from seq_helpers import SequenceDiagram

d = SequenceDiagram(
    "Sequence Demander un conge",
    "Un agent soumet une demande de conge (annuel ou permission)",
    width=26, height=34, x_max=240, y_top=330, y_bot=-2, y_start=310,
)
d.set_participants([
    (20, 'Agent', True),
    (85, "Interface conges", False),
    (170, 'Systeme (backend + BD)', False),
    (232, "Chef d'unite", True),
])

# ==== REF au diagramme d'authentification ====
d.fragment('ref', "Se connecter (voir diagramme d'authentification)",
           h=12)

# ==== Naviguer vers ses conges ====
d.msg(0, 1, "Cliquer sur 'Conges' (menu)", step=1, dy=10)
d.msg(1, 2, "Recuperer les conges de l'agent (GET /api/conges/?employee=me)",
      step=2)
d.msg(2, 1, "Retour : liste + solde annuel", ret=True, step=3)
d.msg(1, 0, "Afficher liste + bouton 'Nouvelle demande'",
      ret=True, step=4)

# ==== Ouvrir formulaire ====
d.msg(0, 1, "Cliquer sur 'Nouvelle demande'", step=5, dy=10)
d.msg(1, 0, "Afficher le formulaire (type, dates, motif)",
      ret=True, step=6)

# ==== Remplir type + verif solde annuel unique ====
d.msg(0, 1, "Choisir le type (Annuel / Permission)", step=7, dy=10)
d.fragment('opt', "Type Annuel + deja pris cette annee", h=18)
d.msg(1, 0,
      "[ERREUR] 'Vous avez deja pris votre conge annuel cette annee'",
      ret=True, step='V1', dy=8)

# ==== Remplir dates + verif ====
d.msg(0, 1, "Saisir les dates (debut, fin)", step=8, dy=10)
d.fragment('opt', "Date fin < Date debut", h=18)
d.msg(1, 0, "[ERREUR] 'La date de fin doit etre apres la date de debut'",
      ret=True, step='V2', dy=8)

# ==== Cliquer envoyer + validation serveur ====
d.msg(0, 1, "Cliquer sur 'Envoyer' (bouton actif si validations OK)",
      step=9, dy=12)
d.msg(1, 2, "Envoyer la demande (POST /api/conges/)", step=10)
d.msg(2, 2, "Verifier chevauchement (conge/mission/maladie)",
      step=11, dy=8)

# ==== Fragment alt : selon la verification serveur ====
d.fragment('alt', "Selon la verification serveur", h=140)

# Cas nominal
d.alt_case("Aucun chevauchement + solde suffisant", first=True)
d.msg(2, 2, "Creer la demande (statut EN_ATTENTE)", step=12, dy=8)
d.msg(2, 3, "Notifier le chef d'unite d'une nouvelle demande",
      step=13)
d.msg(2, 1, "Retour : demande creee", ret=True, step=14)
d.msg(1, 0, "Afficher : 'Demande envoyee au chef pour validation'",
      ret=True, step=15)

# Erreur 1 : chevauchement
d.alt_case("Chevauchement detecte")
d.msg(2, 1,
      "[ERREUR HTTP 400] 'Chevauchement : deja un conge du 12/08 au 20/08'",
      ret=True, step='E1')
d.msg(1, 0, "Afficher : 'Ces dates sont deja prises'",
      ret=True, step='E1b')

# Erreur 2 : solde insuffisant
d.alt_case("Solde de conge insuffisant")
d.msg(2, 1,
      "[ERREUR HTTP 400] 'Solde insuffisant : 15 jours restants pour 30 demandes'",
      ret=True, step='E2')
d.msg(1, 0, "Afficher : 'Solde insuffisant pour cette demande'",
      ret=True, step='E2b')

# Erreur 3 : regle ASECNA 30 jours strict annuel
d.alt_case("Conge annuel != 30 jours")
d.msg(2, 1,
      "[ERREUR HTTP 400] 'Le conge annuel doit faire exactement 30 jours'",
      ret=True, step='E3')
d.msg(1, 0, "Afficher : 'Le conge annuel ASECNA est de 30 jours obligatoires'",
      ret=True, step='E3b')

d.note("Regles metier ASECNA appliquees automatiquement : "
       "conge annuel = 30 jours strict, anti-chevauchement, "
       "solde annuel plafonne, notification systematique du chef.",
       w=220, h=10)

d.save('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
       'diagrammes UML/7_diagramme_de_sequence_demander_conge.png')

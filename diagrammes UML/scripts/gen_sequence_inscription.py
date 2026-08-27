"""Sequence Inscription d'un suppleant - verification en TEMPS REEL.
La verification du matricule et de l'email se fait pendant la saisie,
avant meme d'envoyer la demande.
"""
from seq_helpers import SequenceDiagram

d = SequenceDiagram(
    "Sequence Inscription d'un suppleant",
    "Un chef d'unite suppleant cree son compte (pas d'authentification prealable)",
    width=24, height=26, x_max=220, y_top=260, y_bot=-2, y_start=240,
)
d.set_participants([
    (20, 'Suppleant', True),
    (80, "Interface d'inscription", False),
    (150, 'Systeme (AUT + BD)', False),
    (210, 'Administrateur', True),
])

# ==== Etapes 1-3 : ouvrir + remplir ====
d.msg(0, 1, "Appuyer sur 'S'inscrire'", step=1)
d.msg(1, 0, "Afficher la page du formulaire d'inscription", ret=True, step=2)
d.msg(0, 1, "Remplir les informations (nom, matricule, email, mot de passe)",
      step=3, dy=10)

# --- Marque le debut du cadre 'sd' juste avant l'etape 4 ---
frame_top = d.mark() - 2

# ==== Etape 4 : verification en temps reel du matricule/email ====
d.msg(1, 2, "Verifier la disponibilite du matricule et de l'email",
      step=4)

# Fragment alt : selon la verification en temps reel
d.fragment('alt', "Selon la verification en temps reel", h=115)

# Branche nominale (matricule libre) : flux complet 5 -> 12
d.alt_case("Matricule et email uniques", first=True)
d.msg(2, 1, "OK, donnees disponibles", ret=True, step=5)
d.msg(1, 0, "Bouton 'Envoyer' active", ret=True, step=6)
d.msg(0, 1, "Cliquer sur 'Envoyer la demande'", step=7, dy=10)
d.msg(1, 2, "Transmettre les informations", step=8)
d.msg(2, 2, "Creer le compte utilisateur (statut : Inactif)", step=9, dy=8)
d.msg(2, 3, "Notifier l'administrateur d'une nouvelle inscription", step=10)
d.msg(2, 1, "Retour : compte cree, en attente d'activation",
      ret=True, step=11)
d.msg(1, 0, "Afficher : 'Compte cree, en attente d'activation'",
      ret=True, step=12)

# Branche erreur (matricule pris) : E1 -> E2 puis STOP
d.alt_case("Matricule ou email deja utilise")
d.msg(2, 1, "[ERREUR] 'Ce matricule est deja associe a un compte'",
      ret=True, step='E1')
d.msg(1, 0, "Afficher l'erreur sur le champ, bouton 'Envoyer' desactive",
      ret=True, step='E2')

d.note("Le compte reste inactif jusqu'a activation par l'administrateur. "
       "L'utilisateur ne peut se connecter qu'apres validation manuelle.",
       w=200, h=10)

d.save('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
       'diagrammes UML/4_diagramme_de_sequence_inscription_suppleant.png')

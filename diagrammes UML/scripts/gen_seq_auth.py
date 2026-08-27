"""Sequence Authentification - reflet exact de l'application.
L'utilisateur arrive DIRECTEMENT sur la page de connexion (redirection auto).
Pas de bouton 'Se connecter' avant : le seul bouton est celui pour SOUMETTRE.
"""
from seq_helpers import SequenceDiagram

d = SequenceDiagram(
    "Sequence Authentification",
    "Un utilisateur se connecte a l'application",
    width=24, height=28, x_max=220, y_top=260, y_bot=-2, y_start=240,
)
d.set_participants([
    (20, 'Utilisateur', True),
    (85, "Ecran de connexion", False),
    (160, 'Systeme (AUT + BD)', False),
])

# ==== Etape 1 : acceder a l'application ====
d.msg(0, 1, "Acceder a l'application (redirection auto si non connecte)",
      step=1)
d.msg(1, 0, "Afficher la page de connexion (matricule + mot de passe)",
      ret=True, step=2)

# ==== Etape 3 : saisir matricule + verif format ====
d.msg(0, 1, "Saisir le matricule (ex: cmr0001)", step=3, dy=10)
d.fragment('opt', "Format matricule invalide", h=18)
d.msg(1, 0, "[ERREUR] 'Format attendu : 3 lettres + 4 chiffres'",
      ret=True, step='V1', dy=8)

# ==== Etape 4 : saisir mot de passe + verif ====
d.msg(0, 1, "Saisir le mot de passe", step=4, dy=12)
d.fragment('opt', "Mot de passe vide ou trop court", h=18)
d.msg(1, 0, "[ERREUR] 'Le mot de passe doit contenir au moins 6 caracteres'",
      ret=True, step='V2', dy=8)

# ==== Etape 5-6-7 : cliquer + envoi + verif serveur ====
d.msg(0, 1, "Cliquer sur 'Se connecter' (activee si formulaire valide)",
      step=5, dy=12)
d.msg(1, 2, "Envoyer les identifiants (POST /api/auth/login/)", step=6)
d.msg(2, 2, "Verifier utilisateur + mot de passe + compte actif",
      step=7, dy=8)

# ==== Fragment alt : 4 cas selon la verification serveur ====
d.fragment('alt', "Selon la verification serveur", h=100)

# Cas nominal
d.alt_case("Utilisateur trouve + mot de passe correct + compte actif",
           first=True)
d.msg(2, 2, "Generer les jetons JWT (access 15 min + refresh 7 j)",
      step=8, dy=8)
d.msg(2, 1, "Retour : {access_token, refresh_token, user}",
      ret=True, step=9)
d.msg(1, 1, "Stocker les jetons localement", step=10, dy=8)
d.msg(1, 0, "Rediriger vers le tableau de bord", ret=True, step=11)

# Erreur 1 : matricule inconnu
d.alt_case("Matricule inconnu")
d.msg(2, 1, "[ERREUR] 'Aucun compte avec ce matricule' (HTTP 401)",
      ret=True, step='E1')
d.msg(1, 0, "Afficher l'erreur", ret=True, step='E1b')

# Erreur 2 : mot de passe incorrect
d.alt_case("Mot de passe incorrect")
d.msg(2, 1, "[ERREUR] 'Mot de passe incorrect' (HTTP 401)",
      ret=True, step='E2')
d.msg(1, 0, "Afficher l'erreur", ret=True, step='E2b')

# Erreur 3 : compte inactif
d.alt_case("Compte non active par l'administrateur")
d.msg(2, 1, "[ERREUR] 'Compte inactif' (HTTP 401)",
      ret=True, step='E3')
d.msg(1, 0, "Afficher : 'Votre compte est en attente d'activation'",
      ret=True, step='E3b')

d.note("Le jeton d'acces expire au bout de 15 minutes et est renouvele "
       "automatiquement par le refresh token pendant 7 jours.",
       w=200, h=10)

d.save('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
       'diagrammes UML/6_diagramme_de_sequence_authentification.png')

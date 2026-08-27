"""Sequence Validation d'un conge - reflet EXACT de l'application.
Le chef voit la liste des demandes avec bouton 'Valider' directement sur chaque ligne.
Popup exact affiche en cas de conflit : {message, conflits, suggestion}.
"""
from seq_helpers import SequenceDiagram

d = SequenceDiagram(
    "Sequence Validation d'un conge",
    "Le chef d'unite valide une demande depuis la liste 'En attente'",
    width=26, height=28, x_max=240, y_top=260, y_bot=-2, y_start=240,
)
d.set_participants([
    (20, "Chef d'unite", True),
    (85, "Interface conges", False),
    (170, 'Systeme (backend + BD)', False),
    (232, 'Agent', True),
])

# ==== REF au diagramme d'authentification ====
d.fragment('ref', "Se connecter (voir diagramme d'authentification)",
           h=12)

# ==== Naviguer et afficher la liste ====
d.msg(0, 1, "Cliquer sur 'Conges' (menu)", step=1, dy=10)
d.msg(1, 2, "Recuperer les demandes (GET /api/conges/)", step=2)
d.msg(2, 1, "Retour : liste filtree sur l'unite du chef", ret=True, step=3)
d.msg(1, 0, "Afficher la liste avec boutons 'Valider' / 'Refuser'",
      ret=True, step=4)

# ==== Cliquer sur Valider ====
d.msg(0, 1, "Cliquer sur 'Valider' (sur la ligne d'une demande)",
      step=5, dy=10)
d.msg(1, 2, "Envoyer la validation (POST /api/conges/{id}/valider/)",
      step=6)

# ==== Verification statut ====
d.msg(2, 2, "Verifier statut (encore EN_ATTENTE ?)", step=7, dy=8)
d.fragment('opt', "Demande deja traitee", h=18)
d.msg(2, 1, "[ERREUR] 'Cette demande a deja ete traitee'",
      ret=True, step='E1', dy=8)

# ==== Detection conflit IA ====
d.msg(2, 2, "Detecter les conflits d'effectif (algorithme IA)",
      step=8, dy=10)

# ==== Fragment alt : conflit ou pas ====
d.fragment('alt', "Selon la detection de conflit", h=95)

# Cas nominal
d.alt_case("Aucun conflit d'effectif", first=True)
d.msg(2, 2, "Mettre a jour la demande (statut VALIDEE)", step=9, dy=8)
d.msg(2, 2, "Debiter le solde de l'agent (jours_decomptes)",
      step=10, dy=8)
d.msg(2, 3, "Notifier l'agent : conge valide", step=11)
d.msg(2, 1, "Retour : succes", ret=True, step=12)
d.msg(1, 0, "Afficher : 'Le conge a ete valide'",
      ret=True, step=13)

# Cas conflit d'effectif
d.alt_case("Conflit d'effectif detecte")
d.msg(2, 1,
      "[ERREUR HTTP 409] {message: 'Conflit d effectif detecte', "
      "conflits: [13], suggestion: 'Utiliser /api/coulissement/proposer'}",
      ret=True, step='E2')
d.msg(1, 0,
      "Afficher alerte : 'Impossible de valider : Conflit d effectif detecte'",
      ret=True, step='E2b')

d.note("Comportement reel de l'application : le message d'erreur est affiche "
       "dans une alerte navigateur exactement au format JSON renvoye par le backend.",
       w=220, h=10)

d.save('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
       'diagrammes UML/5_diagramme_de_sequence_validation_conge.png')

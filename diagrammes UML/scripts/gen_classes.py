"""Diagramme de classes ASECNA - noir sur blanc.
Layout en grille propre : les traits ne croisent plus les boites.
"""
import math
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

DPI = 200
fig, ax = plt.subplots(figsize=(30, 22), dpi=DPI)
ax.set_xlim(0, 260)
ax.set_ylim(0, 170)
ax.set_aspect('equal')
ax.axis('off')


def klass(x, y, w, h, name, attrs):
    """Classe UML (nom + compartiment attributs)."""
    ax.add_patch(Rectangle((x, y), w, h, fill=True, fc='white',
                           ec='black', lw=1.4))
    hh = 4
    ax.add_patch(Rectangle((x, y + h - hh), w, hh,
                           fill=True, fc='white', ec='black', lw=1.4))
    ax.text(x + w / 2, y + h - hh / 2, name, ha='center', va='center',
            fontsize=11.5, fontweight='bold')
    for i, a in enumerate(attrs):
        ax.text(x + 0.8, y + h - hh - (i + 1) * 1.6 + 0.4,
                a, ha='left', va='center', fontsize=8.7)
    return dict(x=x, y=y, w=w, h=h, name=name)


def _port(box, side, offset=0.5):
    """Retourne un point sur un cote du rectangle (left/right/top/bottom).
    offset : 0..1 le long du cote."""
    if side == 'left':
        return (box['x'], box['y'] + box['h'] * offset)
    if side == 'right':
        return (box['x'] + box['w'], box['y'] + box['h'] * offset)
    if side == 'top':
        return (box['x'] + box['w'] * offset, box['y'] + box['h'])
    if side == 'bottom':
        return (box['x'] + box['w'] * offset, box['y'])
    return (box['x'] + box['w'] / 2, box['y'] + box['h'] / 2)


def link(a_box, a_side, b_box, b_side, waypoints=None, mult_a='', mult_b='',
         label='', arrow='none', a_off=0.5, b_off=0.5):
    """Trait ortogonal entre deux classes (via waypoints optionnels)."""
    pa = _port(a_box, a_side, a_off)
    pb = _port(b_box, b_side, b_off)
    pts = [pa]
    if waypoints:
        pts.extend(waypoints)
    pts.append(pb)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color='black', lw=1.1)

    # Decorateur cote a
    if arrow in ('composition', 'aggregation'):
        size = 1.4
        p1 = pts[0]
        p2 = pts[1]
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        cx = p1[0] + math.cos(ang) * size
        cy = p1[1] + math.sin(ang) * size
        pts_diamond = [
            (p1[0], p1[1]),
            (cx - math.sin(ang) * size * 0.6, cy + math.cos(ang) * size * 0.6),
            (cx + math.cos(ang) * size, cy + math.sin(ang) * size),
            (cx + math.sin(ang) * size * 0.6, cy - math.cos(ang) * size * 0.6),
        ]
        fc = 'black' if arrow == 'composition' else 'white'
        ax.add_patch(plt.Polygon(pts_diamond, fill=True, fc=fc,
                                 ec='black', lw=1.1))

    # Multiplicites
    if mult_a:
        px, py = pts[0]
        if a_side == 'left':
            ax.text(px + 1.5, py + 1.2, mult_a, fontsize=9)
        elif a_side == 'right':
            ax.text(px - 3.5, py + 1.2, mult_a, fontsize=9)
        elif a_side == 'top':
            ax.text(px + 1.2, py + 0.8, mult_a, fontsize=9)
        else:
            ax.text(px + 1.2, py - 2.4, mult_a, fontsize=9)
    if mult_b:
        px, py = pts[-1]
        if b_side == 'left':
            ax.text(px + 1.5, py + 1.2, mult_b, fontsize=9)
        elif b_side == 'right':
            ax.text(px - 3.5, py + 1.2, mult_b, fontsize=9)
        elif b_side == 'top':
            ax.text(px + 1.2, py + 0.8, mult_b, fontsize=9)
        else:
            ax.text(px + 1.2, py - 2.4, mult_b, fontsize=9)

    if label:
        # Label au milieu du dernier segment
        mid = ((pts[-2][0] + pts[-1][0]) / 2, (pts[-2][1] + pts[-1][1]) / 2)
        ax.text(mid[0] + 1.5, mid[1] + 1.2, label, fontsize=9, style='italic')


# ---------- Titre ----------
ax.text(110, 167, 'DIAGRAMME DE CLASSES',
        ha='center', fontsize=22, fontweight='bold')
ax.text(110, 162, 'Modele metier du progiciel ASECNA',
        ha='center', fontsize=13, style='italic')

# ==========================================================
# GRILLE :
#   Ligne 1 (y=125..155) : Representation | Utilisateur | (vide)
#   Ligne 2 (y=95..125)  : Agence         | Employe     | DemandeConge
#   Ligne 3 (y=65..95)   : Unite          | TypeConge   | Mission
#   Ligne 4 (y=35..65)   : CategoriePro   | SoldeConge  | Competence
#   Ligne 5 (y=5..35)    : HeuresManuelles| Notification| PropositionCoulissement | Maladie
# ==========================================================

# Colonnes X
C1 = 5
C2 = 80
C3 = 155

# ---------- Ligne 1 ----------
representation = klass(C1, 130, 42, 25, 'Representation', [
    '- code : String',
    '- nom : String',
    '- pays : String',
    '- representant : Utilisateur',
])
utilisateur = klass(C2, 130, 42, 25, 'Utilisateur', [
    '- username : String',
    '- nom : String',
    '- prenom : String',
    '- role : String',
    '- matricule : String',
    '+ nom_complet()',
])

# ---------- Ligne 2 ----------
agence = klass(C1, 100, 42, 25, 'Agence', [
    '- type_agence : String',
    '- ville : String',
    '- responsable : Utilisateur',
    '- representation : Representation',
])
employe = klass(C2, 100, 42, 25, 'Employe', [
    '- matricule : String',
    '- poste : String',
    '- regime_travail : Bureau|Quart',
    '- date_embauche : Date',
    '- is_active : Booleen',
    '+ est_agent_quart()',
])
demande = klass(C3, 100, 55, 25, 'DemandeConge', [
    '- date_debut : Date',
    '- date_fin : Date',
    '- jours_decomptes : Decimal',
    '- motif : Texte',
    '- statut : String',
    '- motif_refus : Texte',
    '- valide_par : Utilisateur',
])

# ---------- Ligne 3 ----------
unite = klass(C1, 70, 42, 25, 'Unite', [
    '- nom : String',
    '- effectif_cible : Entier',
    '- effectif_minimum : Entier',
    '- horaires_type : String',
    '+ effectif_disponible(date)',
])
type_conge = klass(C2, 70, 42, 25, 'TypeConge', [
    '- code : String',
    '- libelle : String',
    '- max_jours_annee : Entier',
    '- decompte_jours_ouvres : Booleen',
])
mission = klass(C3, 70, 55, 25, 'Mission', [
    '- motif : Texte',
    '- lieu : String',
    '- date_debut : Date',
    '- date_fin : Date',
    '- statut : String',
    '- cout_estime : Decimal',
])

# ---------- Ligne 4 ----------
categorie = klass(C1, 40, 42, 25, 'CategoriePro', [
    '- code : String',
    '- libelle : String',
    '- description : Texte',
])
solde = klass(C2, 40, 42, 25, 'SoldeConge', [
    '- annee : Entier',
    '- solde_acquis : Decimal',
    '- solde_pris : Decimal',
    '- solde_restant : Decimal',
])
competence = klass(C3, 40, 55, 25, 'Competence', [
    '- type_competence : String',
    '- date_obtention : Date',
    '- date_expiration : Date',
    '- niveau : String',
    '+ est_valide()',
    '+ jours_avant_expiration()',
])

# ---------- Ligne 5 ----------
heures = klass(C1, 10, 42, 25, 'HeuresManuelles', [
    '- annee : Entier',
    '- semaine : Entier',
    '- heures_effectuees : Decimal',
    '- commentaire : Texte',
    '- modifie_par : Utilisateur',
])
notification = klass(C2, 10, 42, 25, 'Notification', [
    '- type_notification : String',
    '- titre : String',
    '- contenu : Texte',
    '- lue : Booleen',
    '- date_envoi : DateTime',
])
proposition = klass(C3, 10, 55, 25, 'PropositionCoulissement', [
    '- date_debut_proposee : Date',
    '- date_fin_proposee : Date',
    '- decalage_jours : Entier',
    '- message_chef : Texte',
    '- suggere_par_ia : Booleen',
    '- statut : String',
])

# Maladie a droite du dernier (nouvelle colonne)
maladie = klass(C3 + 60, 10, 42, 25, 'Maladie', [
    '- date_debut : Date',
    '- date_fin_prevue : Date',
    '- numero_certificat : String',
    '- statut : String',
])

# ==========================================================
# RELATIONS (routes ortogonales pour eviter les croisements)
# ==========================================================

# Representation -- Agence (composition) : vertical direct
link(representation, 'bottom', agence, 'top',
     mult_a='1', mult_b='*', arrow='composition', a_off=0.5, b_off=0.5)

# Agence -- Unite (composition) : vertical direct
link(agence, 'bottom', unite, 'top',
     mult_a='1', mult_b='*', arrow='composition', a_off=0.5, b_off=0.5)

# Unite -- Employe (aggregation) : Unite.right -> Employe.left via wp
link(unite, 'right', employe, 'left',
     mult_a='1', mult_b='*', arrow='aggregation', label='affecte',
     a_off=0.7, b_off=0.3)

# CategoriePro -- Employe : CategoriePro.right -> Employe.left
link(categorie, 'right', employe, 'left',
     mult_a='1', mult_b='*', a_off=0.7, b_off=0.15,
     waypoints=[(70, 47.5), (70, 105)])

# Utilisateur -- Employe : vertical (composition)
link(utilisateur, 'bottom', employe, 'top',
     mult_a='1', mult_b='1', label='possede', arrow='composition',
     a_off=0.5, b_off=0.5)

# Employe -- DemandeConge : Employe.right -> DemandeConge.left
link(employe, 'right', demande, 'left',
     mult_a='1', mult_b='*', label='soumet', a_off=0.5, b_off=0.5)

# Employe -- Mission : Employe.right -> Mission.left, offset different pour
# eviter d'ecraser la fleche precedente
link(employe, 'right', mission, 'left',
     mult_a='1', mult_b='*', label='effectue',
     a_off=0.25, b_off=0.7,
     waypoints=[(140, 105), (140, 82.5)])

# Employe -- Competence : contourner
link(employe, 'right', competence, 'left',
     mult_a='1', mult_b='*', label='detient',
     a_off=0.1, b_off=0.7,
     waypoints=[(148, 100), (148, 55)])

# TypeConge -- DemandeConge : TypeConge.right -> Demande.bottom
link(type_conge, 'right', demande, 'bottom',
     mult_a='1', mult_b='*',
     a_off=0.7, b_off=0.1,
     waypoints=[(146, 82.5), (146, 100)])

# TypeConge -- SoldeConge : vertical direct
link(type_conge, 'bottom', solde, 'top',
     mult_a='1', mult_b='*', a_off=0.5, b_off=0.5)

# Employe -- SoldeConge : Employe.bottom -> SoldeConge.top offset gauche
link(employe, 'bottom', solde, 'top',
     mult_a='1', mult_b='*', a_off=0.2, b_off=0.15)

# DemandeConge -- PropositionCoulissement : contour bas
link(demande, 'bottom', proposition, 'top',
     mult_a='1', mult_b='*', label='concerne',
     a_off=0.5, b_off=0.5,
     waypoints=[(182.5, 60)])

# Employe -- HeuresManuelles : Employe.left -> Heures.top
link(employe, 'left', heures, 'top',
     mult_a='1', mult_b='*',
     a_off=0.15, b_off=0.8,
     waypoints=[(66, 100), (66, 40), (46, 40), (46, 35)])

# Utilisateur -- Notification : Utilisateur.left -> Notification.top
link(utilisateur, 'left', notification, 'top',
     mult_a='1', mult_b='*', label='recoit',
     a_off=0.15, b_off=0.4,
     waypoints=[(75, 132), (75, 45), (95, 45), (95, 35)])

# Employe -- Maladie : Employe.right -> Maladie.top (long contour bas)
link(employe, 'right', maladie, 'top',
     mult_a='1', mult_b='*',
     a_off=0.05, b_off=0.5,
     waypoints=[(220, 100), (220, 40), (215, 40), (215, 35)])

# ---------- Legende ----------
ax.text(110, 3,
        "Losange plein = composition   Losange vide = agregation   "
        "Trait simple = association   Multiplicites : 1, *",
        ha='center', va='center', fontsize=10, style='italic')

out = ('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
       'diagrammes UML/2_diagramme_de_classes.png')
plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
print('OK:', out)

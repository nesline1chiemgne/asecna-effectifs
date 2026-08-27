"""Diagramme de cas d'utilisation ASECNA - noir sur blanc.
3 acteurs : Representation, Chef d'unite (herite d'Agent), Agent.
Relation d'heritage entre Chef d'unite et Agent (fleche triangle vide).
Tous les CU incluent S'authentifier (rail commun).
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, FancyArrowPatch, Polygon
import math

DPI = 200
fig, ax = plt.subplots(figsize=(28, 20), dpi=DPI)
ax.set_xlim(0, 160)
ax.set_ylim(0, 108)
ax.set_aspect('equal')
ax.axis('off')


def actor(x, y, name, subtitle=None):
    ax.add_patch(plt.Circle((x, y + 3.0), 1.1, fill=False, ec='black', lw=1.6))
    ax.plot([x, x], [y + 1.9, y - 1.6], color='black', lw=1.6)
    ax.plot([x - 1.7, x + 1.7], [y + 0.6, y + 0.6], color='black', lw=1.6)
    ax.plot([x, x - 1.3], [y - 1.6, y - 3.4], color='black', lw=1.6)
    ax.plot([x, x + 1.3], [y - 1.6, y - 3.4], color='black', lw=1.6)
    ax.text(x, y - 4.5, name, ha='center', va='top',
            fontsize=16, fontweight='bold')
    if subtitle:
        ax.text(x, y - 5.9, subtitle, ha='center', va='top',
                fontsize=13.5, style='italic')


def usecase(x, y, w, h, label):
    ax.add_patch(Ellipse((x, y), w, h, fill=True, fc='white',
                         ec='black', lw=1.3))
    ax.text(x, y, label, ha='center', va='center', fontsize=14)
    return (x, y, w, h)


def link_side(actor_x, actor_y, uc, side='right'):
    ux, uy, uw, uh = uc
    if side == 'right':
        ex, ey = ux - uw / 2, uy
        sx, sy = actor_x + 1.8, actor_y + 0.5
    elif side == 'left':
        ex, ey = ux + uw / 2, uy
        sx, sy = actor_x - 1.8, actor_y + 0.5
    ax.plot([sx, ex], [sy, ey], color='black', lw=0.9)


def package(x, y, w, h, title):
    tab_w = min(w * 0.4, 22)
    ax.add_patch(Rectangle((x, y + h), tab_w, 2.2,
                           fill=False, ec='black', lw=1.2))
    ax.text(x + 1.2, y + h + 1.1, title, ha='left', va='center',
            fontsize=14.5, fontweight='bold')
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec='black', lw=1.2))


def inheritance_arrow(from_actor_x, from_actor_y, to_actor_x, to_actor_y):
    """Fleche d'heritage UML (triangle vide) de Chef -> Agent.
    Signifie : le Chef d'unite est un Agent (est-un)."""
    # points d'attache
    dx = to_actor_x - from_actor_x
    dy = to_actor_y - from_actor_y
    dist = math.sqrt(dx * dx + dy * dy)
    ux, uy = dx / dist, dy / dist
    # Depart : au dessus de la tete du chef (y+5)
    sx = from_actor_x + ux * 5
    sy = from_actor_y + uy * 5
    # Arrivee : bord de la tete de l'agent (~5 unites avant)
    tri_size = 2.2
    ex = to_actor_x - ux * (5 + tri_size)
    ey = to_actor_y - uy * (5 + tri_size)
    # Trait
    ax.plot([sx, ex], [sy, ey], color='black', lw=1.5)
    # Triangle vide
    ang = math.atan2(uy, ux)
    p1 = (to_actor_x - ux * 5, to_actor_y - uy * 5)
    p2 = (ex - math.sin(ang) * tri_size * 0.7,
          ey + math.cos(ang) * tri_size * 0.7)
    p3 = (ex + math.sin(ang) * tri_size * 0.7,
          ey - math.cos(ang) * tri_size * 0.7)
    tri = Polygon([p1, p2, p3], fill=True, fc='white', ec='black', lw=1.5)
    ax.add_patch(tri)


# ---------- Titre ----------
ax.text(80, 105, "DIAGRAMME DE CAS D'UTILISATION",
        ha='center', va='top', fontsize=23, fontweight='bold')
ax.text(80, 101.5, "Progiciel de gestion d'effectifs et de planification ASECNA",
        ha='center', va='top', fontsize=16, style='italic')

# ==========================================================
# 3 ACTEURS
# Representation en haut
# Agent au milieu (super-classe)
# Chef d'unite en bas (herite de Agent)
# ==========================================================
actor(6, 88, 'Représentation', 'ASECNA Cameroun')
actor(6, 55, 'Agent', 'Employé (bureau ou quart)')
actor(6, 20, "Chef d'unité", 'CNS Douala')

# ---------- HERITAGE : Chef d'unite --|> Agent ----------
# fleche remonte de Chef vers Agent
inheritance_arrow(6, 20, 6, 55)
# Label heritage
ax.text(9, 37, 'hérite', fontsize=14, style='italic', color='black')

# ==========================================================
# UN SEUL GRAND PACKAGE regroupant TOUS les cas d'utilisation
# (y compris S'authentifier)
# ==========================================================
package(20, 2, 120, 96, "Progiciel ASECNA - Fonctionnalites")

# --- Cas Representation (haut) ---
uc_r1 = usecase(35, 92, 22, 4.5, 'Consulter les effectifs')
uc_r2 = usecase(35, 86, 22, 4.5, 'Suivre les validations')
uc_r3 = usecase(35, 80, 22, 4.5, "Gérer les profils")

link_side(6, 88, uc_r1, 'right')
link_side(6, 88, uc_r2, 'right')
link_side(6, 88, uc_r3, 'right')

# --- Cas Agent (milieu) ---
uc_a1 = usecase(35, 69, 24, 4.5, 'Demander un congé')
uc_a2 = usecase(35, 63, 24, 4.5, 'Consulter ses congés')
uc_a3 = usecase(35, 57, 24, 4.5, 'Consulter ses missions')
uc_a4 = usecase(35, 51, 24, 4.5, 'Consulter ses compétences')
uc_a5 = usecase(35, 45, 24, 4.5, 'Consulter ses heures')

for uc in (uc_a1, uc_a2, uc_a3, uc_a4, uc_a5):
    link_side(6, 55, uc, 'right')

# --- Cas Chef d'unite (bas) : Valider et Refuser separes ---
uc_cS = usecase(35, 37, 24, 4.5, 'Inscription du suppléant')
uc_c0 = usecase(35, 31, 24, 4.5, 'Valider un congé')
uc_c1 = usecase(35, 26, 24, 4.5, 'Refuser un congé')
uc_c2 = usecase(35, 21, 24, 4.5, 'Créer une mission')
uc_c3 = usecase(35, 16, 24, 4.5, 'Déclarer une maladie')
uc_c4 = usecase(35, 11, 24, 4.5, 'Ajuster les heures des agents')
uc_c5 = usecase(35, 6, 24, 4.5, 'Proposer un coulissement')

for uc in (uc_cS, uc_c0, uc_c1, uc_c2, uc_c3, uc_c4, uc_c5):
    link_side(6, 20, uc, 'right')

# ==========================================================
# S'AUTHENTIFIER (a droite, cas central)
# ==========================================================
uc_auth = usecase(122, 50, 22, 5, "S'authentifier")

# Rail vertical + traits pointilles vers S'authentifier
FAISCEAU_X = 100
ax.plot([FAISCEAU_X, FAISCEAU_X], [7, 92], color='black', lw=0.9,
        linestyle=(0, (5, 3)))

all_ucs = (uc_r1, uc_r2, uc_r3,
           uc_a1, uc_a2, uc_a3, uc_a4, uc_a5,
           uc_c0, uc_c1, uc_c2, uc_c3, uc_c4, uc_c5)
# NB : uc_cS (Inscription du suppleant) n'est PAS reliee a S'authentifier
# car c'est l'action qui precede la creation du compte
for uc in all_ucs:
    ux, uy, uw, uh = uc
    ax.plot([ux + uw / 2, FAISCEAU_X], [uy, uy], color='black', lw=0.9,
            linestyle=(0, (5, 3)))

# Fleche rail -> S'authentifier
arr = FancyArrowPatch(
    (FAISCEAU_X, 50), (uc_auth[0] - uc_auth[2] / 2, uc_auth[1]),
    arrowstyle='->', color='black', lw=1.1,
    linestyle=(0, (5, 3)), mutation_scale=14
)
ax.add_patch(arr)
ax.text((FAISCEAU_X + uc_auth[0]) / 2, 51.5, '«include»',
        ha='center', va='bottom', fontsize=14, style='italic',
        fontweight='bold')

# ==========================================================
# LEGENDE
# ==========================================================
LEG_X, LEG_Y, LEG_W, LEG_H = 100, 26, 58, 22
ax.add_patch(Rectangle((LEG_X, LEG_Y - LEG_H), LEG_W, LEG_H,
                       fill=True, fc='white', ec='black', lw=1.0))
ax.plot([LEG_X + LEG_W - 3, LEG_X + LEG_W],
        [LEG_Y, LEG_Y - 3], color='black', lw=1.0)
ax.text(LEG_X + 1.5, LEG_Y - 3.5,
        "Legende :", fontsize=14.5, fontweight='bold')
lignes = [
    "Trait continu    = association acteur-CU",
    "Trait pointille  = relation <<include>>",
    "Triangle vide    = heritage (est-un)",
    "",
    "Chef d'unite herite d'Agent :",
    "il fait aussi tout ce que fait un Agent.",
]
for i, l in enumerate(lignes):
    ax.text(LEG_X + 1.5, LEG_Y - 7 - i * 2.5, l, fontsize=13.5)

# Legende trait bas
ax.text(80, 2,
        "Trait continu = association acteur-CU        "
        "Trait pointille avec fleche = relation <<include>>",
        ha='center', va='center', fontsize=14, style='italic')

out = ('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
       'diagrammes UML/1_diagramme_cas_utilisation.png')
plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
print('OK:', out)

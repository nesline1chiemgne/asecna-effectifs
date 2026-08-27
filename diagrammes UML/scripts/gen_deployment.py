"""Diagramme de deploiement ASECNA - noir sur blanc, propre.

Architecture : 4 noeuds physiques (Poste utilisateur web, Smartphone agent,
Serveur applicatif, Serveur base de donnees).
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

DPI = 200
fig, ax = plt.subplots(figsize=(24, 16), dpi=DPI)
ax.set_xlim(0, 200)
ax.set_ylim(0, 120)
ax.set_aspect('equal')
ax.axis('off')


def node3d(x, y, w, h, title, subtitle=''):
    """Dessine un noeud 3D (rectangle avec un decrochage haut-droite)."""
    depth = 2.2
    # face avant
    ax.add_patch(Rectangle((x, y), w, h, fill=True, fc='white',
                           ec='black', lw=1.5))
    # dessus (parallelogramme)
    ax.plot([x, x + depth], [y + h, y + h + depth], color='black', lw=1.5)
    ax.plot([x + w, x + w + depth], [y + h, y + h + depth],
            color='black', lw=1.5)
    ax.plot([x + depth, x + w + depth], [y + h + depth, y + h + depth],
            color='black', lw=1.5)
    # cote droit
    ax.plot([x + w, x + w + depth], [y, y + depth], color='black', lw=1.5)
    ax.plot([x + w + depth, x + w + depth], [y + depth, y + h + depth],
            color='black', lw=1.5)
    # titre
    ax.text(x + w / 2, y + h - 2, title, ha='center', va='center',
            fontsize=13, fontweight='bold')
    if subtitle:
        ax.text(x + w / 2, y + h - 4.5, subtitle, ha='center', va='center',
                fontsize=10, style='italic')
    return (x, y, w, h)


def artifact(x, y, w, h, name, tech=''):
    """Rectangle simple = artefact deploye (application)."""
    ax.add_patch(Rectangle((x, y), w, h, fill=True, fc='white',
                           ec='black', lw=1.1))
    # petit repere UML artifact (rectangle en haut a droite)
    ax.add_patch(Rectangle((x + w - 3.5, y + h - 2.3), 2.5, 1.6,
                           fill=False, ec='black', lw=0.9))
    ax.text(x + w - 2.25, y + h - 1.5, '✁', ha='center', va='center',
            fontsize=8)  # ciseaux comme icone artefact
    ax.text(x + w / 2, y + h - 4, name, ha='center', va='center',
            fontsize=11, fontweight='bold')
    if tech:
        ax.text(x + w / 2, y + h - 6, tech, ha='center', va='center',
                fontsize=9, style='italic')


def com(a, b, protocol='', vertical=False):
    """Fleche de communication entre deux noeuds avec label."""
    xa, ya, wa, ha = a
    xb, yb, wb, hb = b
    # points de rendez-vous
    if vertical:
        pa = (xa + wa / 2, ya)
        pb = (xb + wb / 2, yb + hb)
    else:
        if xa + wa < xb:
            pa = (xa + wa, ya + ha / 2)
            pb = (xb, yb + hb / 2)
        else:
            pa = (xa, ya + ha / 2)
            pb = (xb + wb, yb + hb / 2)
    arr = FancyArrowPatch(pa, pb, arrowstyle='<->',
                          color='black', lw=1.4, mutation_scale=15)
    ax.add_patch(arr)
    if protocol:
        ax.text((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 + 1.5,
                '<<' + protocol + '>>', ha='center', va='center',
                fontsize=10, style='italic')


# ---------- Titre ----------
ax.text(100, 116, 'DIAGRAMME DE DEPLOIEMENT',
        ha='center', fontsize=22, fontweight='bold')
ax.text(100, 112, 'Architecture technique du progiciel ASECNA',
        ha='center', fontsize=13, style='italic')

# ---------- Noeud 1 : Poste utilisateur (Chef d'unite / Representation) ----------
n1 = node3d(5, 65, 45, 35, ':Poste utilisateur',
            'Windows / macOS + Navigateur')
artifact(9, 74, 37, 12, 'Application web ASECNA',
         'React 18 + TypeScript + Vite')

# ---------- Noeud 2 : Smartphone (Agent) ----------
n2 = node3d(5, 15, 45, 35, ':Smartphone Agent',
            'Android / iOS')
artifact(9, 24, 37, 12, 'Application mobile ASECNA',
         'Flutter 3.19 + Dart')

# ---------- Noeud 3 : Serveur applicatif ----------
n3 = node3d(85, 55, 60, 50, ':Serveur applicatif',
            'Linux Ubuntu 22 / port 8000')
artifact(90, 82, 50, 12, 'Backend REST ASECNA',
         'Django 5 + DRF + SimpleJWT')
artifact(90, 65, 50, 12, 'Service IA (Coulissement)',
         'Groq API - Llama 3')

# ---------- Noeud 4 : Serveur base de donnees ----------
n4 = node3d(150, 25, 45, 35, ':Serveur base de donnees',
            'MySQL 8 / port 3306')
artifact(154, 34, 37, 12, 'Base ASECNA_DB',
         'Schema relationnel')

# ---------- Communications ----------
# Poste web <-> Serveur applicatif
com((5, 65, 45, 35), (85, 55, 60, 50),
    protocol='HTTPS / REST + JWT')
# Smartphone <-> Serveur applicatif
com((5, 15, 45, 35), (85, 55, 60, 50),
    protocol='HTTPS / REST + JWT')
# Serveur applicatif <-> Base de donnees
com((85, 55, 60, 50), (150, 25, 45, 35),
    protocol='TCP / SQL')

# ---------- Legende ----------
ax.text(100, 5,
        'Noeud 3D = machine physique   Rectangle avec icone = artefact deploye   '
        'Fleche = canal de communication',
        ha='center', va='center', fontsize=10, style='italic')

out = ('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
       'diagrammes UML/3_diagramme_de_deploiement.png')
plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
print('OK:', out)

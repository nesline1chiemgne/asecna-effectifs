"""Helpers partages pour les diagrammes de sequence UML.
Noir sur blanc, textes en francais, format uniforme."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon

DPI = 200


class SequenceDiagram:
    def __init__(self, title, subtitle, width=26, height=22,
                 x_max=240, y_top=218, y_bot=-2, y_start=200):
        self.fig, self.ax = plt.subplots(figsize=(width, height), dpi=DPI)
        self.ax.set_xlim(0, x_max)
        self.ax.set_ylim(y_bot - 15, y_top + 25)
        self.ax.set_aspect('equal')
        self.ax.axis('off')
        self.x_max = x_max
        self.y_top = y_top
        self.y_bot = y_bot
        self.y = y_start
        # Titre
        self.ax.text(x_max / 2, y_top + 22, "DIAGRAMME DE SEQUENCE",
                     ha='center', fontsize=20, fontweight='bold')
        self.ax.text(x_max / 2, y_top + 17, subtitle,
                     ha='center', fontsize=13, style='italic')
        self.positions = []
        self.labels = []

    def set_participants(self, participants):
        """participants = liste de tuples (x, name, is_actor)"""
        self.positions = [p[0] for p in participants]
        for x, name, is_actor in participants:
            if is_actor:
                self._actor(x, self.y_top, name)
            else:
                self._obj(x, self.y_top - 3, name)
        for x in self.positions:
            self._lifeline(x, self.y_top, self.y_bot)

    def _actor(self, x, y_top, name):
        self.ax.add_patch(plt.Circle((x, y_top - 3), 2, fill=False,
                                     ec='black', lw=1.8))
        self.ax.plot([x, x], [y_top - 5, y_top - 12], color='black', lw=1.8)
        self.ax.plot([x - 3, x + 3], [y_top - 7, y_top - 7],
                     color='black', lw=1.8)
        self.ax.plot([x, x - 2.5], [y_top - 12, y_top - 15],
                     color='black', lw=1.8)
        self.ax.plot([x, x + 2.5], [y_top - 12, y_top - 15],
                     color='black', lw=1.8)
        self.ax.text(x, y_top - 17, name, ha='center', va='top',
                     fontsize=15, fontweight='bold')

    def _obj(self, x, y_top, name):
        w = max(len(name) * 1.1 + 6, 22)
        self.ax.add_patch(Rectangle((x - w / 2, y_top - 6), w, 6,
                                    fill=True, fc='white', ec='black', lw=1.5))
        self.ax.text(x, y_top - 3, ':' + name, ha='center', va='center',
                     fontsize=14, fontweight='bold')

    def _lifeline(self, x, y_top, y_bot):
        self.ax.plot([x, x], [y_top - 20, y_bot], color='black',
                     lw=0.8, linestyle=(0, (4, 4)))

    def msg(self, i_from, i_to, label, ret=False, step=None, dy=8):
        """Message entre 2 participants (indices).
        Si i_from == i_to : dessine une boucle self-message (U retour)."""
        self.y -= dy
        if step is not None:
            label = f"{step}. {label}"
        ls = (0, (5, 3)) if ret else '-'
        x_from = self.positions[i_from]
        x_to = self.positions[i_to]

        if i_from == i_to:
            # Self-message : petit U vers la droite avec fleche de retour
            loop_w = 10
            loop_h = 3
            # Aller (horizontal)
            self.ax.plot([x_from, x_from + loop_w],
                         [self.y, self.y],
                         color='black', lw=1.2, linestyle=ls)
            # Descendre
            self.ax.plot([x_from + loop_w, x_from + loop_w],
                         [self.y, self.y - loop_h],
                         color='black', lw=1.2, linestyle=ls)
            # Retour avec fleche
            arr = FancyArrowPatch((x_from + loop_w, self.y - loop_h),
                                   (x_from, self.y - loop_h),
                                   arrowstyle='->', color='black',
                                   lw=1.2, mutation_scale=14, linestyle=ls)
            self.ax.add_patch(arr)
            # Label a droite de la boucle
            self.ax.text(x_from + loop_w + 2, self.y - loop_h / 2, label,
                         ha='left', va='center', fontsize=13)
            # Consommer un peu plus d'espace vertical (la boucle prend de la place)
            self.y -= 2
        else:
            arr = FancyArrowPatch((x_from, self.y), (x_to, self.y),
                                   arrowstyle='->', color='black',
                                   lw=1.2, mutation_scale=14, linestyle=ls)
            self.ax.add_patch(arr)
            mid = (x_from + x_to) / 2
            self.ax.text(mid, self.y + 1.6, label,
                         ha='center', va='bottom', fontsize=13)

    def err_msg(self, i_from, i_to, label, step=None, dy=8):
        """Message d'erreur (trait normal mais label prefixe ERREUR)."""
        self.msg(i_from, i_to, "[ERREUR] " + label, ret=True, step=step, dy=dy)

    def sep(self, txt, dy=6, w_offset=8):
        """Separateur horizontal avec label."""
        self.y -= dy
        left = self.positions[0] - w_offset
        right = self.positions[-1] + w_offset
        self.ax.plot([left, right], [self.y + 3, self.y + 3],
                     color='black', lw=1.0, linestyle=(0, (4, 3)))
        self.ax.text((left + right) / 2, self.y + 5, txt,
                     ha='center', va='center', fontsize=13, style='italic')

    def fragment(self, label, sub='', h=30, dy=6):
        """Cadre alt/opt UML. Retourne le y_top pour usage ulterieur."""
        y_top = self.y - dy
        left = self.positions[0] - 8
        right = self.positions[-1] + 8
        self.ax.add_patch(Rectangle((left, y_top - h), right - left, h,
                                    fill=False, ec='black', lw=1.3))
        lab_w = 14
        self.ax.add_patch(Rectangle((left, y_top - 4), lab_w, 4,
                                    fill=True, fc='white',
                                    ec='black', lw=1.3))
        self.ax.text(left + 1, y_top - 2, label,
                     ha='left', va='center', fontsize=13, fontweight='bold')
        if sub:
            self.ax.text(left + lab_w + 3, y_top - 2, '[' + sub + ']',
                         ha='left', va='center', fontsize=13, style='italic')
        # Reserver de l'espace SOUS le header
        self.y = y_top - 5
        return y_top

    def alt_case(self, txt, first=False):
        """Separateur interne d'un fragment alt : [condition].
        first=True pour le premier case (pas de ligne de separation)."""
        # Espace avant : plus grand pour les cas suivants
        self.y -= 4 if first else 12
        left = self.positions[0] - 8
        right = self.positions[-1] + 8
        if not first:
            self.ax.plot([left, right], [self.y + 5, self.y + 5],
                         color='black', lw=1.0, linestyle=(0, (4, 3)))
        # bande blanche derriere le label
        text_w = len(txt) * 1.5 + 6
        self.ax.add_patch(Rectangle((left + 2, self.y + 2.5),
                                    text_w, 4,
                                    fill=True, fc='white', ec='none'))
        self.ax.text(left + 4, self.y + 4.5, '[' + txt + ']',
                     fontsize=13.5, style='italic', va='center',
                     fontweight='bold')
        self.y -= 3

    def note(self, txt, y=None, w=100, h=8, x=None):
        """Note UML (coin plie)."""
        if y is None:
            y = self.y_bot + 5
        if x is None:
            x = (self.x_max - w) / 2
        poly = Polygon(
            [(x, y), (x + w - 3, y), (x + w, y - 3),
             (x + w, y - h), (x, y - h)],
            fill=True, fc='white', ec='black', lw=1.0)
        self.ax.add_patch(poly)
        self.ax.plot([x + w - 3, x + w - 3, x + w],
                     [y, y - 3, y - 3], color='black', lw=1.0)
        self.ax.text(x + w / 2, y - h / 2, txt, ha='center', va='center',
                     fontsize=13, style='italic')

    def legend(self):
        self.ax.text(self.x_max / 2, self.y_bot - 12,
                     "Trait continu = message emis   "
                     "Trait pointille = retour ou erreur   "
                     "Fragment alt = alternative",
                     ha='center', va='center', fontsize=13, style='italic')

    def sd_frame(self, name, start_y=None, end_y=None):
        """Cadre UML 'sd' autour d'une partie de la sequence.
        start_y : y du haut du cadre (par defaut : sous les participants).
        end_y   : y du bas du cadre (par defaut : self.y - 4).
        L'onglet 'sd Nom' apparait au-dessus du cadre en haut a gauche."""
        left = self.positions[0] - 10
        right = self.positions[-1] + 10
        top = start_y if start_y is not None else (self.y_top - 25)
        bottom = end_y if end_y is not None else (self.y - 4)
        # Rectangle principal
        self.ax.add_patch(Rectangle((left, bottom), right - left, top - bottom,
                                     fill=False, ec='black', lw=1.8))
        # Onglet en haut a gauche (au-dessus du cadre)
        tab_w = max(14, len(name) * 1.5 + 8)
        tab_h = 4.5
        self.ax.add_patch(Rectangle((left, top), tab_w, tab_h,
                                     fill=True, fc='white',
                                     ec='black', lw=1.8))
        self.ax.text(left + 1.5, top + tab_h / 2,
                     'sd  ' + name, ha='left', va='center',
                     fontsize=14, fontweight='bold')

    def mark(self):
        """Renvoie la position y courante pour la reutiliser plus tard
        (utile pour delimiter un cadre sd sur une partie precise)."""
        return self.y

    def save(self, path):
        self.legend()
        self.fig.savefig(path, dpi=DPI, bbox_inches='tight', facecolor='white')
        print('OK:', path)
        plt.close(self.fig)

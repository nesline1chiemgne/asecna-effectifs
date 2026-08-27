"""Genere les 5 diagrammes UML en PNG haute resolution (5000px de large).

Base sur le fonctionnement REEL de l'application ASECNA :
  - Modeles Django : apps/authentication, employees, conges, missions,
    competences, coulissement, notifications, horaires, chatbot, heures
  - Flux : inscription suppleant, validation conge (avec detection conflits)
  - Deploiement : Django + MySQL + Redis + React + Flutter + Groq

Sortie : PNG dans le meme dossier.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Ellipse, Circle
from matplotlib.lines import Line2D
import matplotlib.patches as mpatches

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = 200  # 25 inches * 200 DPI = 5000px

# Palette corporate ASECNA
COL_PRIMARY = '#0D47A1'     # Bleu ASECNA
COL_SECONDARY = '#1976D2'
COL_ACCENT = '#F57C00'      # Orange
COL_SUCCESS = '#2E7D32'
COL_DANGER = '#C62828'
COL_BG = '#FFFFFF'
COL_LIGHT = '#F5F5F5'
COL_BORDER = '#78909C'
COL_TEXT = '#212121'
COL_MUTED = '#616161'


# ============================================================
# 1) DIAGRAMME DE CAS D'UTILISATION
# ============================================================
def diagramme_cas_utilisation():
    fig, ax = plt.subplots(figsize=(25, 15))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis('off')
    ax.set_facecolor(COL_BG)

    # Titre
    ax.text(50, 57, "DIAGRAMME DE CAS D'UTILISATION — ASECNA Effectifs",
            ha='center', fontsize=22, fontweight='bold', color=COL_PRIMARY)
    ax.text(50, 54.5, "Gestion des effectifs et planification (Unite CNS Douala)",
            ha='center', fontsize=13, color=COL_MUTED, style='italic')

    # Boite systeme
    sys_box = FancyBboxPatch((17, 5), 66, 46,
                              boxstyle='round,pad=0.5,rounding_size=1',
                              facecolor='#FAFAFA', edgecolor=COL_PRIMARY, linewidth=2.5)
    ax.add_patch(sys_box)
    ax.text(50, 49, 'Systeme ASECNA Effectifs',
            ha='center', fontsize=15, fontweight='bold', color=COL_PRIMARY,
            style='italic')

    # ---------- Acteurs ----------
    def stick_figure(x, y, label, color):
        # Tete
        ax.add_patch(Circle((x, y + 3.4), 0.7, facecolor=color, edgecolor='black', linewidth=1.5))
        # Corps
        ax.plot([x, x], [y + 2.7, y + 0.5], color='black', linewidth=1.8)
        # Bras
        ax.plot([x - 1.1, x + 1.1], [y + 2.2, y + 2.2], color='black', linewidth=1.8)
        # Jambes
        ax.plot([x, x - 0.8], [y + 0.5, y - 0.9], color='black', linewidth=1.8)
        ax.plot([x, x + 0.8], [y + 0.5, y - 0.9], color='black', linewidth=1.8)
        # Label
        ax.text(x, y - 2.2, label, ha='center', fontsize=11.5, fontweight='bold', color=color)

    # Acteurs a gauche : Employe, Chef d'unite
    stick_figure(6, 40, 'Employe (Agent)', COL_SUCCESS)
    stick_figure(6, 20, "Chef d'unite", COL_PRIMARY)
    # Acteurs a droite : DRH, Administrateur
    stick_figure(94, 40, 'DRH Agence', COL_ACCENT)
    stick_figure(94, 20, 'Administrateur', COL_DANGER)

    # ---------- Cas d'utilisation ----------
    def usecase(x, y, w, h, txt, color=COL_SECONDARY):
        e = FancyBboxPatch((x - w/2, y - h/2), w, h,
                            boxstyle='round,pad=0.15,rounding_size=1.5',
                            facecolor='white', edgecolor=color, linewidth=1.8)
        ax.add_patch(e)
        ax.text(x, y, txt, ha='center', va='center', fontsize=10, color=COL_TEXT,
                wrap=True)

    # Colonne 1 (agent)
    usecase(28, 45, 15, 3.2, "S'authentifier (JWT)")
    usecase(28, 41, 15, 3.2, "Consulter mon profil")
    usecase(28, 37, 15, 3.2, "Deposer une demande\nde conge")
    usecase(28, 33, 15, 3.2, "Consulter mes conges\net leur statut")
    usecase(28, 29, 15, 3.2, "Consulter mes\nmissions")
    usecase(28, 25, 15, 3.2, "Consulter mes\ncompetences OACI")
    usecase(28, 21, 15, 3.2, "Consulter mes heures\nde travail")
    usecase(28, 17, 15, 3.2, "Repondre a une\nproposition de\ncoulissement")
    usecase(28, 12.5, 15, 3.2, "Consulter mes\nnotifications")

    # Colonne 2 (partagee agent + chef)
    usecase(50, 45, 15, 3.2, "Se deconnecter", color=COL_MUTED)
    usecase(50, 41, 15, 3.2, "Voir tous les agents\nde son unite", color=COL_PRIMARY)
    usecase(50, 37, 15, 3.2, "Valider un conge", color=COL_PRIMARY)
    usecase(50, 33, 15, 3.2, "Refuser un conge\n(avec motif)", color=COL_PRIMARY)
    usecase(50, 29, 15, 3.2, "Creer / modifier /\nsupprimer une\nmission", color=COL_PRIMARY)
    usecase(50, 25, 15, 3.2, "Declarer une\nmaladie", color=COL_PRIMARY)
    usecase(50, 21, 15, 3.2, "Ajuster les heures\nd'un agent", color=COL_PRIMARY)
    usecase(50, 17, 15, 3.2, "Consulter analytics\net graphiques", color=COL_PRIMARY)
    usecase(50, 12.5, 15, 3.2, "Interroger le\nchatbot ASECNA", color=COL_PRIMARY)
    usecase(50, 8.5, 15, 2.6, "Proposer un\ncoulissement", color=COL_PRIMARY)

    # Colonne 3 (chef + admin/DRH)
    usecase(72, 45, 15, 3.2, "Detecter et resoudre\nles conflits\nd'effectif", color=COL_ACCENT)
    usecase(72, 41, 15, 3.2, "Recevoir des\nsuggestions IA\n(coulissement)", color=COL_ACCENT)
    usecase(72, 37, 15, 3.2, "Escalader une\ndemande vers RH", color=COL_ACCENT)
    usecase(72, 33, 15, 3.2, "Valider en dernier\nrecours (RH)", color=COL_ACCENT)
    usecase(72, 29, 15, 3.2, "Recevoir alertes\ninscription\nsuppleant", color=COL_DANGER)
    usecase(72, 25, 15, 3.2, "Activer un compte\nnouvellement cree", color=COL_DANGER)
    usecase(72, 21, 15, 3.2, "Administrer les\nunites et agents", color=COL_DANGER)
    usecase(72, 17, 15, 3.2, "Gerer les types\nde conges", color=COL_DANGER)
    usecase(72, 12.5, 15, 3.2, "Consulter les\nlogs de connexion", color=COL_DANGER)

    # ---------- Liaisons (associations) ----------
    def link(ax_, x1, y1, x2, y2, color='#888', ls='-', lw=1):
        ax_.plot([x1, x2], [y1, y2], color=color, linestyle=ls, linewidth=lw, alpha=0.55)

    # Employe (6,40) -> col1 (agent uses)
    for y in [45, 41, 37, 33, 29, 25, 21, 17, 12.5]:
        link(ax, 8, 40, 20.5, y)
    # Employe -> col2 seulement 'se deconnecter'
    link(ax, 8, 40, 42.5, 45)

    # Chef d'unite (6,20) -> tout col1 (car il est aussi employe pour ses propres actions) et tout col2
    for y in [45, 41, 37, 33, 29, 25, 21, 17, 12.5]:
        link(ax, 8, 20, 20.5, y, color=COL_PRIMARY, ls=':')
    for y in [45, 41, 37, 33, 29, 25, 21, 17, 12.5, 8.5]:
        link(ax, 8, 20, 42.5, y, color=COL_PRIMARY)
    # Chef -> col3 (conflits/IA/escalade)
    for y in [45, 41, 37]:
        link(ax, 8, 20, 64.5, y, color=COL_PRIMARY)

    # DRH (94,40) -> escalade + validation RH
    link(ax, 92, 40, 79.5, 37, color=COL_ACCENT)
    link(ax, 92, 40, 79.5, 33, color=COL_ACCENT)

    # Admin (94,20) -> col3 admin
    for y in [29, 25, 21, 17, 12.5]:
        link(ax, 92, 20, 79.5, y, color=COL_DANGER)

    # Legende
    leg_x = 3
    leg_y = 4
    ax.add_patch(FancyBboxPatch((leg_x, leg_y - 3), 94, 4,
                                 boxstyle='round,pad=0.2,rounding_size=0.5',
                                 facecolor='#EEF3FB', edgecolor=COL_PRIMARY, linewidth=1))
    ax.text(leg_x + 1, leg_y - 0.5, 'Legende :',
            fontsize=11, fontweight='bold', color=COL_PRIMARY)
    ax.plot([leg_x + 11, leg_x + 14], [leg_y - 0.5, leg_y - 0.5], color='#888', lw=1.2)
    ax.text(leg_x + 14.5, leg_y - 0.5, "Employe -> Cas d'utilisation", fontsize=10)
    ax.plot([leg_x + 35, leg_x + 38], [leg_y - 0.5, leg_y - 0.5], color=COL_PRIMARY, lw=1.2)
    ax.text(leg_x + 38.5, leg_y - 0.5, "Chef d'unite -> Cas d'utilisation", fontsize=10)
    ax.plot([leg_x + 60, leg_x + 63], [leg_y - 0.5, leg_y - 0.5], color=COL_ACCENT, lw=1.2)
    ax.text(leg_x + 63.5, leg_y - 0.5, "DRH", fontsize=10)
    ax.plot([leg_x + 70, leg_x + 73], [leg_y - 0.5, leg_y - 0.5], color=COL_DANGER, lw=1.2)
    ax.text(leg_x + 73.5, leg_y - 0.5, "Administrateur", fontsize=10)
    ax.text(leg_x + 1, leg_y - 2, "Note : le chef d'unite dispose aussi de toutes les fonctions d'un agent pour son propre compte (heritage implicite).",
            fontsize=9.5, style='italic', color=COL_MUTED)

    out = os.path.join(HERE, '1_diagramme_cas_utilisation.png')
    plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f'[OK] {out}')


# ============================================================
# 2) DIAGRAMME DE CLASSES
# ============================================================
def diagramme_classes():
    fig, ax = plt.subplots(figsize=(30, 20))
    ax.set_xlim(0, 200)
    ax.set_ylim(0, 130)
    ax.axis('off')
    ax.set_facecolor(COL_BG)

    ax.text(100, 126, "DIAGRAMME DE CLASSES — ASECNA Effectifs",
            ha='center', fontsize=24, fontweight='bold', color=COL_PRIMARY)
    ax.text(100, 122.5, "Modele du domaine (base sur les modeles Django reels)",
            ha='center', fontsize=13, color=COL_MUTED, style='italic')

    # Une classe : titre + attributs + methodes
    def klass(x, y, w, name, attrs, methods=None, color=COL_PRIMARY):
        methods = methods or []
        h_title = 3.5
        h_attr = 1.7 * max(len(attrs), 1) + 1
        h_meth = 1.7 * len(methods) + 1 if methods else 0
        h = h_title + h_attr + h_meth
        # cadre
        rect = FancyBboxPatch((x, y - h), w, h,
                               boxstyle='round,pad=0.1,rounding_size=0.4',
                               facecolor='white', edgecolor=color, linewidth=1.8)
        ax.add_patch(rect)
        # bandeau titre
        title_rect = Rectangle((x + 0.05, y - h_title), w - 0.1, h_title,
                                facecolor=color, edgecolor='none')
        ax.add_patch(title_rect)
        ax.text(x + w/2, y - h_title/2, name, ha='center', va='center',
                fontsize=11, fontweight='bold', color='white')
        # separateur
        ax.plot([x, x + w], [y - h_title, y - h_title], color=color, lw=1)
        # attributs
        for i, a in enumerate(attrs):
            ax.text(x + 0.5, y - h_title - 1 - i * 1.7, a,
                    fontsize=8.5, color=COL_TEXT, family='monospace')
        # separateur bas
        if methods:
            ax.plot([x, x + w], [y - h_title - h_attr, y - h_title - h_attr],
                    color=color, lw=1, linestyle=':')
            for i, m in enumerate(methods):
                ax.text(x + 0.5, y - h_title - h_attr - 1 - i * 1.7, m,
                        fontsize=8.5, color=COL_MUTED, family='monospace',
                        style='italic')
        return (x, y, w, h)

    # Ligne 1 : Organisation (haut)
    representation = klass(3, 118, 26, 'Representation',
        ['- code : String', '- nom : String', '- pays : String',
         '+ representant : User [0..1]'])
    agence = klass(35, 118, 28, 'Agence',
        ['- type_agence : Enum', '- ville : String',
         '+ representation : Representation',
         '+ responsable : User [0..1]'])
    unite = klass(69, 118, 30, 'Unite',
        ['- effectif_cible : int', '- effectif_minimum : int', '- horaires_type : Enum',
         '+ agence : Agence', '+ chef_unite : User'],
        ['+ effectif_disponible(date)', '+ a_un_conflit_effectif(date)'])
    user = klass(105, 118, 30, 'User (AbstractUser)',
        ['- username : String {unique}', '- email : String',
         '- role : Enum {EMPLOYE, CHEF_UNITE,\n                 RH_AGENCE, ADMIN}',
         '- nom, prenom : String',
         '- matricule : String {unique}',
         '- telephone : String',
         '- is_active : bool'],
        ['+ nom_complet : property'])
    categorie = klass(141, 118, 26, 'CategoriePro',
        ['- code : String', '- libelle : String',
         '- description : Text'])
    login_hist = klass(171, 118, 26, 'LoginHistory',
        ['+ user : User',
         '- ip_address : String',
         '- user_agent : String',
         '- success : bool',
         '- timestamp : DateTime'])

    # Ligne 2 : Employee au centre + horaires
    employee = klass(69, 92, 40, 'Employee',
        ['+ user : User [1..1]', '+ unite : Unite', '+ categorie : CategoriePro',
         '- matricule : String {unique}', '- poste : String',
         '- regime_travail : Enum {BUREAU, QUART}',
         '- date_embauche : Date',
         '- date_naissance : Date',
         '- is_active : bool'],
        ['+ est_agent_quart : property'])

    quart = klass(114, 92, 30, 'QuartAlternanceHebdo',
        ['+ employee : Employee', '- annee : int', '- semaine_iso : int',
         '- cible_heures : Decimal',
         '- heures_planifiees : Decimal',
         '- heures_realisees : Decimal',
         '- statut_conformite : Enum'])

    heures_man = klass(148, 92, 30, 'HeuresManuelles',
        ['+ employee : Employee', '- annee : int', '- semaine : int',
         '- heures_effectuees : Decimal',
         '- commentaire : Text',
         '+ modifie_par : User',
         '- date_modification : DateTime'])

    # Ligne 3 : Conges
    leave_type = klass(3, 68, 25, 'LeaveType',
        ['- code : String', '- libelle : String',
         '- max_jours_annee : int',
         '- decompte_jours_ouvres : bool'])

    leave_balance = klass(31, 68, 27, 'LeaveBalance',
        ['+ employee : Employee', '+ leave_type : LeaveType',
         '- annee : int',
         '- solde_acquis : Decimal',
         '- solde_pris : Decimal',
         '- solde_restant : Decimal'])

    leave_request = klass(61, 68, 40, 'LeaveRequest',
        ['+ employee : Employee', '+ leave_type : LeaveType',
         '- date_debut, date_fin : Date',
         '- jours_decomptes : Decimal',
         '- motif : Text',
         '- justificatif_url : URL',
         '- statut : Enum {EN_ATTENTE, EN_ATTENTE_RH,',
         '   PROPOSITION_COULISSEMENT, VALIDEE,',
         '   REFUSEE, EN_COURS, TERMINEE, ANNULEE}',
         '- motif_refus : Text',
         '+ valide_par : User [0..1]',
         '+ remplacant : Employee [0..1]'],
        ['+ calculer_jours()', '+ statut_effectif : property'])

    permission = klass(104, 68, 27, 'PermissionRequest',
        ['+ employee : Employee', '+ permission_type : PermissionType',
         '- date_debut, date_fin : Date',
         '- statut : Enum',
         '+ valide_par : User'])

    perm_type = klass(134, 68, 24, 'PermissionType',
        ['- code, libelle : String',
         '- categorie : Enum {HEUREUX,\n                    MALHEUREUX}',
         '- duree_jours_max : int'])

    maladie = klass(161, 68, 36, 'Maladie',
        ['+ employee : Employee',
         '- date_debut : Date',
         '- date_fin_prevue : Date',
         '- date_fin_reelle : Date [0..1]',
         '- numero_certificat_medical : String',
         '+ leave_request_interrompu : LeaveRequest [0..1]',
         '- jours_conge_restitues : Decimal',
         '+ declaree_par : User'])

    # Ligne 4 : Missions, Competences
    mission = klass(3, 34, 32, 'Mission',
        ['+ employee : Employee', '+ unite : Unite',
         '- motif : String', '- lieu : String',
         '- date_debut, date_fin : Date',
         '- statut : Enum {BROUILLON,\n           EN_ATTENTE, VALIDEE, REFUSEE,',
         '           EN_COURS, TERMINEE, ANNULEE}',
         '+ demande_par : User',
         '- cout_estime : Decimal'])

    skill = klass(38, 34, 26, 'Skill',
        ['- code : String', '- libelle : String',
         '- duree_validite_mois : int',
         '- obligatoire_pour_atc : bool'])

    emp_skill = klass(67, 34, 30, 'EmployeeSkill',
        ['+ employee : Employee', '+ skill : Skill',
         '- date_obtention : Date',
         '- date_expiration : Date',
         '- niveau : String'])

    conflit = klass(100, 34, 33, 'ConflitEffectif',
        ['+ unite : Unite', '- date_critique : Date',
         '- effectif_prevu : int',
         '- seuil_minimum : int',
         '- evenement_declencheur : String',
         '- evenements_conflictuels : JSON',
         '- statut : Enum',
         '+ chef_unite : User',
         '+ proposition : PropositionCoulissement'])

    proposition = klass(136, 34, 35, 'PropositionCoulissement',
        ['+ leave_request : LeaveRequest', '+ conflit : ConflitEffectif',
         '- date_debut_initiale : Date', '- date_fin_initiale : Date',
         '- date_debut_proposee : Date', '- date_fin_proposee : Date',
         '- decalage_jours : int',
         '+ propose_par : User', '- message_chef : Text',
         '- suggere_par_ia : bool',
         '- statut : Enum'])

    notification = klass(173, 34, 26, 'Notification',
        ['+ user : User', '- type_notification : String',
         '- titre : String', '- contenu : Text',
         '- lue : bool', '- date_envoi : DateTime',
         '- metadata : JSON',
         '- is_favorite : bool'])

    # Chatbot
    predefined_q = klass(3, 8, 28, 'PredefinedQuestion',
        ['- code : String', '- categorie : Enum',
         '- question : String', '- ordre : int'])

    chat_conv = klass(34, 8, 26, 'ChatConversation',
        ['+ user : User', '- titre : String',
         '- created_at : DateTime'])

    chat_msg = klass(63, 8, 32, 'ChatMessage',
        ['+ conversation : ChatConversation',
         '- role : Enum {user, assistant, system}',
         '- content : Text',
         '- question_code : String',
         '- tokens_used : int',
         '- duree_ms : int'])

    rappel = klass(98, 8, 32, 'RappelProactifIA',
        ['+ destinataire : User',
         '- type_rappel : Enum (10 valeurs)',
         '- titre : String', '- message : Text',
         '+ employee_concerne : Employee',
         '- date_evenement : Date',
         '- canal : Enum {in_app, email, push}'])

    # ---------- Relations ----------
    def arrow(ax_, x1, y1, x2, y2, style='->', color=COL_MUTED, lw=1.3, label='', label_pos=0.5):
        arr = FancyArrowPatch((x1, y1), (x2, y2),
                               arrowstyle=style, mutation_scale=15,
                               color=color, linewidth=lw, alpha=0.75)
        ax_.add_patch(arr)
        if label:
            lx = x1 + (x2 - x1) * label_pos
            ly = y1 + (y2 - y1) * label_pos
            ax_.text(lx, ly + 0.4, label, fontsize=8, color=color, ha='center',
                     bbox=dict(facecolor='white', edgecolor='none', pad=1, alpha=0.85))

    # Representation <- Agence <- Unite
    arrow(ax, 29, 116, 35, 116, label='1..*')
    arrow(ax, 63, 116, 69, 116, label='1..*')
    # Unite <-> User (chef)
    arrow(ax, 99, 116, 105, 116, label='chef_unite')
    # Agence <-> User (responsable)
    arrow(ax, 49, 114, 120, 116, style='->', color='#BBB', lw=1)
    # Categorie
    arrow(ax, 141, 116, 135, 116)

    # User -> LoginHistory
    arrow(ax, 135, 108, 171, 108, label='1..*')

    # Unite -> Employee (1 -> N)
    arrow(ax, 84, 100, 84, 96, label='1..*')
    # User -> Employee (1 -> 1)
    arrow(ax, 120, 100, 100, 96, label='1..1')
    # Categorie -> Employee
    arrow(ax, 154, 100, 105, 96, style='->', color='#BBB', lw=1)

    # Employee -> QuartAlternanceHebdo
    arrow(ax, 109, 90, 114, 90, label='1..*')
    # Employee -> HeuresManuelles
    arrow(ax, 109, 88, 148, 88, label='1..*')

    # Employee -> LeaveRequest
    arrow(ax, 84, 74, 78, 74, style='->', label='1..*')
    # LeaveType -> LeaveRequest
    arrow(ax, 28, 65, 61, 65, style='->', label='')
    # LeaveType -> LeaveBalance
    arrow(ax, 28, 62, 31, 62, label='1..*')
    # Employee -> LeaveBalance
    arrow(ax, 84, 74, 58, 68, style='->', color='#BBB', lw=1)
    # Employee -> Mission
    arrow(ax, 78, 76, 20, 40, style='->', color='#BBB', lw=1)
    # Employee -> EmployeeSkill
    arrow(ax, 84, 76, 82, 40, label='1..*')
    # Skill -> EmployeeSkill
    arrow(ax, 64, 30, 67, 30, label='1..*')
    # LeaveRequest -> PropositionCoulissement
    arrow(ax, 81, 55, 150, 42, style='->', color=COL_ACCENT, lw=1.2, label='ref')
    # ConflitEffectif -> PropositionCoulissement
    arrow(ax, 133, 32, 136, 32, label='1..1', color=COL_ACCENT)
    # Employee -> Maladie
    arrow(ax, 89, 76, 178, 76, style='->', color='#BBB', lw=1)
    # LeaveRequest -> Maladie (interrompu)
    arrow(ax, 101, 60, 178, 68, style='->', color=COL_DANGER, lw=1)
    # Employee -> PermissionRequest
    arrow(ax, 100, 78, 117, 74, style='->', color='#BBB', lw=1)
    # PermissionType -> PermissionRequest
    arrow(ax, 134, 62, 131, 62)
    # User -> Notification
    arrow(ax, 120, 108, 186, 40, style='->', color=COL_SUCCESS, lw=1.2, label='1..*')

    # Chatbot
    arrow(ax, 60, 5, 63, 5, label='1..*')
    arrow(ax, 135, 118, 47, 12, style='->', color=COL_MUTED, lw=0.9)  # User -> ChatConversation
    arrow(ax, 130, 5, 105, 12, style='->', color='#BBB', lw=1)

    # Legende
    ax.text(3, 2, 'Legende :', fontsize=11, fontweight='bold', color=COL_PRIMARY)
    ax.plot([13, 17], [2, 2], color=COL_MUTED, lw=1.3)
    ax.annotate('', xy=(17, 2), xytext=(16, 2),
                arrowprops=dict(arrowstyle='->', color=COL_MUTED, lw=1.3))
    ax.text(18, 2, 'Association / composition', fontsize=10)
    ax.plot([50, 54], [2, 2], color=COL_ACCENT, lw=1.3)
    ax.text(55, 2, 'Lien vers coulissement (declenche par conflit)', fontsize=10, color=COL_ACCENT)
    ax.plot([105, 109], [2, 2], color=COL_DANGER, lw=1.3)
    ax.text(110, 2, 'Interruption / annulation (ex: maladie -> conge)', fontsize=10, color=COL_DANGER)

    out = os.path.join(HERE, '2_diagramme_de_classes.png')
    plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f'[OK] {out}')


# ============================================================
# 3) DIAGRAMME DE DEPLOIEMENT
# ============================================================
def diagramme_deploiement():
    fig, ax = plt.subplots(figsize=(25, 15))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis('off')

    ax.text(50, 57, 'DIAGRAMME DE DEPLOIEMENT — ASECNA Effectifs',
            ha='center', fontsize=22, fontweight='bold', color=COL_PRIMARY)
    ax.text(50, 54.5,
            'Architecture 3-tiers : Client (Web/Mobile) - Serveur applicatif Django - Base de donnees',
            ha='center', fontsize=12, color=COL_MUTED, style='italic')

    def node(x, y, w, h, title, subtitle='', components=None, color=COL_PRIMARY, stereotype='<<device>>'):
        components = components or []
        # Boite 3D
        r = FancyBboxPatch((x, y - h), w, h,
                            boxstyle='round,pad=0.15,rounding_size=0.6',
                            facecolor='white', edgecolor=color, linewidth=2.2)
        ax.add_patch(r)
        # Barre superieure
        top = Rectangle((x + 0.1, y - 3.2), w - 0.2, 3.2, facecolor=color, edgecolor='none', alpha=0.9)
        ax.add_patch(top)
        ax.text(x + w/2, y - 1.2, stereotype, ha='center', va='center', fontsize=9,
                fontstyle='italic', color='white')
        ax.text(x + w/2, y - 2.5, title, ha='center', va='center', fontsize=12,
                fontweight='bold', color='white')
        if subtitle:
            ax.text(x + w/2, y - h + 0.8, subtitle, ha='center', fontsize=8,
                    color=COL_MUTED, style='italic')
        # Composants
        for i, c in enumerate(components):
            cy = y - 4.5 - i * 3.2
            comp_r = FancyBboxPatch((x + 0.8, cy - 2.7), w - 1.6, 2.7,
                                     boxstyle='round,pad=0.1,rounding_size=0.3',
                                     facecolor='#EEF3FB', edgecolor=color, linewidth=1)
            ax.add_patch(comp_r)
            ax.text(x + 1.4, cy - 0.7, '<<component>>', fontsize=7,
                    style='italic', color=COL_MUTED)
            ax.text(x + 1.4, cy - 1.7, c[0], fontsize=9.5, fontweight='bold', color=COL_TEXT)
            if len(c) > 1:
                ax.text(x + 1.4, cy - 2.4, c[1], fontsize=8, color=COL_MUTED)

    # ---- Poste client web (chef d'unite / admin) ----
    node(2, 48, 20, 20, 'Poste utilisateur (Web)',
         subtitle='Windows / macOS / Linux — Navigateur Chrome/Edge',
         components=[
             ('SPA React 18 + TypeScript', 'Vite dev server (port 5173) / Nginx (prod)'),
             ('TailwindCSS + Lucide icons', 'AdminLTE inspired layout'),
             ('Axios (HTTP client) + React-Query', 'Auth JWT Bearer stockee en localStorage'),
             ('React Router v6', '11 pages : Dashboard, Conges, Missions...'),
         ], color=COL_PRIMARY)

    # ---- Smartphone agent ----
    node(25, 48, 18, 20, 'Smartphone agent',
         subtitle='Android 8+ / iOS 13+',
         components=[
             ('Application Flutter 3.19+', 'Dart 3.3, Material Design 3'),
             ('Provider (state management)', 'Persistance via SharedPreferences'),
             ('http package (client REST)', 'Auth JWT + refresh automatique'),
             ('11 ecrans agent + chatbot', 'Mode sombre disponible'),
         ], color=COL_SUCCESS)

    # ---- Serveur applicatif ----
    node(46, 48, 30, 34, "Serveur applicatif ASECNA",
         subtitle='Linux Ubuntu 22.04 LTS — Docker (prod) — Runserver (dev)',
         components=[
             ('Django 5.0 + DRF 3.15', 'WSGI (gunicorn en prod), port 8000'),
             ('SimpleJWT (access 15min, refresh 7j)', 'Rotation + blacklist actives'),
             ('11 apps Django : authentication,', 'employees, conges, missions, competences,'),
             ('coulissement, notifications, horaires,', 'chatbot, heures, organisation'),
             ('drf-spectacular (Swagger + Redoc)', 'Documentation OpenAPI 3.1 auto-generee'),
             ('Celery worker + beat scheduler', 'Taches asynchrones (notifications differees)'),
         ], color=COL_ACCENT)

    # ---- Base de donnees ----
    node(79, 48, 19, 15, 'Serveur base de donnees',
         subtitle='MySQL 8.3 — Port 3307 (dev) / 3306 (prod)',
         components=[
             ('MySQL 8.3 InnoDB', 'Charset utf8mb4, SQL mode STRICT'),
             ('30+ tables generees par ORM', 'Migrations Django versionnees'),
             ('Sauvegardes quotidiennes', 'Retention 30 jours (mysqldump)'),
         ], color='#8E24AA')

    # ---- Cache Redis ----
    node(79, 30, 19, 8, 'Cache Redis',
         subtitle='Redis 7 (127.0.0.1:6379)',
         components=[
             ('Broker Celery + cache Django', 'File d attente des notifications'),
         ], color=COL_DANGER)

    # ---- Service IA externe ----
    node(46, 12, 30, 8, 'Service IA (externe)',
         subtitle='Groq Cloud — llama-3.1-70b-versatile',
         components=[
             ('API HTTP publique', 'Endpoint api.groq.com/openai/v1'),
             ('Utilise par le chatbot (chef seul)', 'Reponses en francais, contexte ASECNA'),
         ], color='#00838F')

    # ---- Connexions (arrows) ----
    def con(x1, y1, x2, y2, label='', color=COL_MUTED, style='--'):
        ax.plot([x1, x2], [y1, y2], color=color, linestyle=style, linewidth=1.6, alpha=0.85)
        # Fleche
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='<->', color=color, lw=1.6, linestyle=style))
        if label:
            lx = (x1 + x2) / 2
            ly = (y1 + y2) / 2
            ax.text(lx, ly + 0.5, label, fontsize=9, color=color, ha='center',
                    bbox=dict(facecolor='white', edgecolor=color, pad=2, boxstyle='round,pad=0.2'))

    # Web -> Django
    con(22, 38, 46, 38, 'HTTPS/REST JSON', COL_PRIMARY)
    # Mobile -> Django
    con(43, 38, 46, 35, 'HTTPS/REST JSON', COL_SUCCESS)
    # Django -> MySQL
    con(76, 35, 79, 40, 'PyMySQL (TCP 3307)', '#8E24AA')
    # Django -> Redis
    con(76, 25, 79, 30, 'redis-py (TCP 6379)', COL_DANGER)
    # Django -> Groq
    con(60, 14, 60, 18, 'HTTPS API', '#00838F')

    # Note flux JWT
    ax.text(2, 6, "Note d'architecture :", fontsize=11, fontweight='bold', color=COL_PRIMARY)
    ax.text(2, 4, "- L'authentification se fait via l'endpoint /api/auth/login/ qui retourne un access token (15min) et un refresh token (7j).",
            fontsize=9.5, color=COL_TEXT)
    ax.text(2, 2.8, "- Tous les appels API portent le header Authorization: Bearer <access>. Le refresh est transparent cote client.",
            fontsize=9.5, color=COL_TEXT)
    ax.text(2, 1.6, "- Sur smartphone physique, le tunnel 'adb reverse tcp:8000 tcp:8000' permet au mobile de joindre le backend.",
            fontsize=9.5, color=COL_TEXT)

    out = os.path.join(HERE, '3_diagramme_de_deploiement.png')
    plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f'[OK] {out}')


# ============================================================
# 4) DIAGRAMME DE SEQUENCE — INSCRIPTION SUPPLEANT (francais pur)
# ============================================================
def sequence_inscription():
    fig, ax = plt.subplots(figsize=(28, 24))
    ax.set_xlim(0, 100)
    ax.set_ylim(-15, 90)
    ax.axis('off')

    ax.text(50, 87, "DIAGRAMME DE SEQUENCE — Inscription d'un suppleant",
            ha='center', fontsize=22, fontweight='bold', color=COL_PRIMARY)
    ax.text(50, 84.5,
            "Un chef d'unite absent designe un suppleant. Celui-ci cree son compte, puis l'administrateur l'active.",
            ha='center', fontsize=12, color=COL_MUTED, style='italic')

    # Acteurs / participants
    actors = [
        ('Suppleant', 8, COL_SUCCESS, 'acteur'),
        ("Page\nd'inscription", 24, COL_PRIMARY, 'ecran'),
        ("Systeme\nde gestion\ndes comptes", 44, COL_ACCENT, 'systeme'),
        ("Registre\ndes\nnotifications", 64, '#00838F', 'systeme'),
        ('Administrateur', 84, COL_DANGER, 'acteur'),
        ("Espace\nd'administration", 94, COL_DANGER, 'ecran'),
    ]

    for name, x, color, kind in actors:
        if kind == 'acteur':
            ax.add_patch(Circle((x, 79), 0.8, facecolor=color, edgecolor='black', lw=1.2))
            ax.plot([x, x], [78.2, 76], color='black', lw=1.5)
            ax.plot([x - 1.1, x + 1.1], [77.5, 77.5], color='black', lw=1.5)
            ax.plot([x, x - 0.9], [76, 74.5], color='black', lw=1.5)
            ax.plot([x, x + 0.9], [76, 74.5], color='black', lw=1.5)
            ax.text(x, 73, name, ha='center', fontsize=10.5, fontweight='bold', color=color)
        else:
            r = FancyBboxPatch((x - 5.5, 74), 11, 5.5,
                                boxstyle='round,pad=0.15,rounding_size=0.5',
                                facecolor=color, edgecolor=color, linewidth=1.5, alpha=0.9)
            ax.add_patch(r)
            ax.text(x, 76.8, name, ha='center', va='center', fontsize=10, fontweight='bold', color='white')
        # Ligne de vie
        ax.plot([x, x], [73, 4], color=color, linewidth=1, linestyle='--', alpha=0.55)

    def activation(x, y_top, y_bot, color):
        r = Rectangle((x - 0.5, y_bot), 1.0, y_top - y_bot,
                       facecolor=color, edgecolor='black', linewidth=0.5, alpha=0.5)
        ax.add_patch(r)

    def msg(x1, x2, y, txt, kind='sync', color='black', note=''):
        style = '->'
        ls = '--' if kind == 'return' else '-'
        arr = FancyArrowPatch((x1, y), (x2, y),
                               arrowstyle=style, mutation_scale=16,
                               color=color, linewidth=1.7, linestyle=ls)
        ax.add_patch(arr)
        mid = (x1 + x2) / 2
        ax.text(mid, y + 0.6, txt, ha='center', fontsize=10, color=color,
                fontweight='bold' if kind != 'return' else 'normal',
                bbox=dict(facecolor='white', edgecolor='none', pad=2, alpha=0.92))
        if note:
            ax.text(mid, y - 1.2, note, ha='center', fontsize=9, color=COL_MUTED, style='italic',
                    bbox=dict(facecolor='#FFFDE7', edgecolor='#F9A825', pad=2, alpha=0.9,
                              boxstyle='round,pad=0.3'))

    # ===== Sequence en francais =====
    y = 68
    activation(24, 70, 6, COL_PRIMARY)
    msg(8, 24, y, "1. Accede a la page d'inscription", color=COL_SUCCESS)
    y -= 3.5
    msg(24, 8, y, "Affichage du formulaire", kind='return', color=COL_PRIMARY)

    y -= 4
    msg(8, 24, y, "2. Renseigne ses informations :\nmatricule, nom, prenom, email, telephone,\nmotif de suppleance et mot de passe (deux fois)",
        color=COL_SUCCESS)

    y -= 5
    msg(24, 24, y, "3. Verifie que les mots de passe sont identiques,\nque le mot de passe fait au moins 8 caracteres\net que le motif de suppleance n'est pas vide",
        color=COL_PRIMARY)

    y -= 5
    activation(44, y + 0.5, 24, COL_ACCENT)
    msg(24, 44, y, "4. Envoie la demande d'inscription", color=COL_PRIMARY)

    y -= 4
    msg(44, 44, y, "5. Verifie que le matricule et l'email\nne sont pas deja utilises et que le mot de passe\nrespecte les regles de securite",
        color=COL_ACCENT)

    y -= 5
    msg(44, 44, y, "6. Cree le compte du suppleant avec le role\n'chef d'unite' et le marque comme INACTIF\n(le mot de passe est chiffre)",
        color=COL_ACCENT,
        note="Le suppleant ne pourra pas encore se connecter — activation manuelle requise")

    y -= 6
    activation(64, y + 0.5, 26, '#00838F')
    msg(44, 64, y, "7. Enregistre une notification 'Nouvelle demande\nde suppleance' destinee aux administrateurs",
        color=COL_ACCENT)

    y -= 4
    msg(64, 44, y, "Notification enregistree", kind='return', color='#00838F')

    y -= 4
    msg(44, 24, y, "8. Confirmation : compte cree, en attente\nd'activation par un administrateur",
        kind='return', color=COL_ACCENT)

    y -= 4
    msg(24, 8, y, "9. Ecran de succes :\n'Votre compte a ete cree, un administrateur va l'activer'",
        kind='return', color=COL_PRIMARY,
        note="Le suppleant est redirige vers la page de connexion apres 2,5 secondes")

    # ===== Zone activation asynchrone (agrandie) =====
    y -= 6.5
    zone_h = 32
    ax.add_patch(FancyBboxPatch((3, y - zone_h), 94, zone_h,
                                 boxstyle='round,pad=0.3,rounding_size=1',
                                 facecolor='#FFF3E0', edgecolor=COL_DANGER, linewidth=2))
    ax.text(50, y - 2, "─── Activation ulterieure par l'administrateur ───",
            ha='center', fontsize=12, fontweight='bold', color=COL_DANGER)

    y -= 5.5
    msg(84, 94, y, "10. Ouvre l'espace d'administration", color=COL_DANGER)
    y -= 4
    msg(94, 64, y, "11. Consulte les notifications non lues", color=COL_DANGER)
    y -= 4
    msg(64, 84, y, "Notification 'Nouvelle demande de suppleance'",
        kind='return', color='#00838F')
    y -= 4.5
    msg(84, 44, y, "12. Verifie le motif de suppleance\net decide d'activer le compte", color=COL_DANGER)
    y -= 5
    msg(44, 44, y, "13. Marque le compte comme ACTIF",
        color=COL_ACCENT,
        note="Le suppleant peut desormais se connecter avec son matricule et son mot de passe")

    # Legende (bien en dehors du cadre orange)
    ax.text(3, -11, 'Legende :', fontsize=12, fontweight='bold', color=COL_PRIMARY)
    ax.plot([13, 18], [-11, -11], color='black', lw=1.8)
    ax.text(19, -11, "Message synchrone (attente d'une reponse)", fontsize=10.5)
    ax.plot([55, 60], [-11, -11], color='black', lw=1.8, linestyle='--')
    ax.text(61, -11, 'Reponse (retour au demandeur)', fontsize=10.5)

    out = os.path.join(HERE, '4_diagramme_de_sequence_inscription_suppleant.png')
    plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f'[OK] {out}')


# ============================================================
# 5) DIAGRAMME DE SEQUENCE — VALIDATION D'UN CONGE (francais pur)
# ============================================================
def sequence_validation_conge():
    fig, ax = plt.subplots(figsize=(30, 24))
    ax.set_xlim(0, 100)
    ax.set_ylim(-12, 100)
    ax.axis('off')

    ax.text(50, 97, "DIAGRAMME DE SEQUENCE — Validation d'une demande de conge",
            ha='center', fontsize=22, fontweight='bold', color=COL_PRIMARY)
    ax.text(50, 94.5,
            "Le chef d'unite valide un conge. Le systeme verifie qu'il n'y a pas de conflit d'effectif ;",
            ha='center', fontsize=12, color=COL_MUTED, style='italic')
    ax.text(50, 92.7,
            "en l'absence de conflit le conge est confirme, le solde de l'agent est mis a jour et une notification lui est envoyee.",
            ha='center', fontsize=12, color=COL_MUTED, style='italic')

    actors = [
        ("Chef d'unite", 5, COL_PRIMARY, 'acteur'),
        ("Page\nCongés", 18, COL_PRIMARY, 'ecran'),
        ("Systeme\nde gestion\ndes conges", 34, COL_ACCENT, 'systeme'),
        ("Verificateur\nde conflits\nd'effectif", 51, '#00838F', 'systeme'),
        ("Registre\ndes soldes\net demandes", 68, '#8E24AA', 'bdd'),
        ("Registre\ndes\nnotifications", 84, COL_SUCCESS, 'systeme'),
        ('Agent', 96, COL_SUCCESS, 'acteur'),
    ]

    for name, x, color, kind in actors:
        if kind == 'acteur':
            ax.add_patch(Circle((x, 88), 0.75, facecolor=color, edgecolor='black', lw=1.2))
            ax.plot([x, x], [87.25, 85.5], color='black', lw=1.5)
            ax.plot([x - 1, x + 1], [86.5, 86.5], color='black', lw=1.5)
            ax.plot([x, x - 0.8], [85.5, 84], color='black', lw=1.5)
            ax.plot([x, x + 0.8], [85.5, 84], color='black', lw=1.5)
            ax.text(x, 82.5, name, ha='center', fontsize=10.5, fontweight='bold', color=color)
        else:
            r = FancyBboxPatch((x - 6, 83), 12, 6,
                                boxstyle='round,pad=0.15,rounding_size=0.5',
                                facecolor=color, edgecolor=color, linewidth=1.5, alpha=0.9)
            ax.add_patch(r)
            ax.text(x, 86, name, ha='center', va='center', fontsize=10, fontweight='bold', color='white')
        ax.plot([x, x], [82, 3], color=color, linewidth=1, linestyle='--', alpha=0.55)

    def activation(x, y_top, y_bot, color):
        r = Rectangle((x - 0.5, y_bot), 1.0, y_top - y_bot,
                       facecolor=color, edgecolor='black', linewidth=0.5, alpha=0.5)
        ax.add_patch(r)

    def msg(x1, x2, y, txt, kind='sync', color='black', note=''):
        ls = '--' if kind == 'return' else '-'
        arr = FancyArrowPatch((x1, y), (x2, y),
                               arrowstyle='->', mutation_scale=15,
                               color=color, linewidth=1.7, linestyle=ls)
        ax.add_patch(arr)
        mid = (x1 + x2) / 2
        ax.text(mid, y + 0.55, txt, ha='center', fontsize=9.8, color=color,
                fontweight='bold' if kind != 'return' else 'normal',
                bbox=dict(facecolor='white', edgecolor='none', pad=2, alpha=0.92))
        if note:
            ax.text(mid, y - 1.1, note, ha='center', fontsize=9, color=COL_MUTED, style='italic',
                    bbox=dict(facecolor='#FFFDE7', edgecolor='#F9A825', pad=2, alpha=0.9,
                              boxstyle='round,pad=0.3'))

    # ---- Sequence en francais uniquement ----
    y = 78
    msg(5, 18, y, "1. Ouvre la page 'Conges' et selectionne le filtre 'En attente'",
        color=COL_PRIMARY)
    y -= 4
    activation(18, y + 0.5, 5, COL_PRIMARY)
    msg(18, 34, y, "2. Demande la liste des conges en attente de validation",
        color=COL_PRIMARY)
    y -= 3.5
    activation(34, y + 0.5, 3, COL_ACCENT)
    activation(68, y + 0.5, 3, '#8E24AA')
    msg(34, 68, y, "3. Recherche des demandes dont le statut est 'en attente'",
        color=COL_ACCENT)
    y -= 3.5
    msg(68, 18, y, "4. Renvoie la liste des demandes trouvees",
        kind='return', color='#8E24AA')

    y -= 5
    msg(5, 18, y, "5. Choisit une demande et clique sur 'Valider'",
        color=COL_PRIMARY)
    y -= 3.5
    msg(18, 34, y, "6. Transmet l'ordre de validation de la demande",
        color=COL_PRIMARY)
    y -= 4
    activation(51, y + 0.5, 10, '#00838F')
    msg(34, 51, y, "7. Demande au verificateur si la periode\nprovoque un conflit d'effectif",
        color=COL_ACCENT,
        note="On compte pour chaque jour les agents deja absents (conges, missions, maladies)")
    y -= 5
    msg(51, 68, y, "8. Consulte l'effectif prevu pour chaque jour de la periode",
        color='#00838F')
    y -= 3.5
    msg(68, 51, y, "9. Renvoie le nombre d'agents disponibles jour par jour",
        kind='return', color='#8E24AA')

    # ===== Branche alternative =====
    y -= 3.5
    ax.add_patch(FancyBboxPatch((14, y - 41), 82, 41,
                                 boxstyle='round,pad=0.3,rounding_size=0.8',
                                 facecolor='#F5F7FA', edgecolor=COL_PRIMARY, linewidth=1.8))
    ax.text(16, y - 1.5, 'alt', fontsize=12, fontweight='bold', color=COL_PRIMARY,
            bbox=dict(facecolor=COL_PRIMARY, edgecolor='none', pad=3, alpha=0.15))

    # --- Cas 1 : aucun conflit ---
    ax.text(55, y - 1.5, "[cas 1 : l'effectif reste suffisant]",
            ha='center', fontsize=11, fontweight='bold', color=COL_SUCCESS)
    y -= 4.5
    msg(51, 34, y, "10a. Aucun conflit d'effectif detecte",
        kind='return', color='#00838F')
    y -= 3.5
    msg(34, 68, y, "11a. Enregistre le conge comme 'valide' et\nnote le nom du chef ainsi que la date de validation",
        color=COL_ACCENT)
    y -= 4.5
    msg(34, 68, y, "12a. Deduit les jours du solde annuel de l'agent",
        color=COL_ACCENT,
        note="Le solde acquis reste inchange ; ce sont le solde pris et le solde restant qui sont mis a jour")
    y -= 5
    activation(84, y + 0.5, y - 3, COL_SUCCESS)
    msg(34, 84, y, "13a. Cree une notification 'Votre conge a ete valide'\ndestinee a l'agent concerne",
        color=COL_ACCENT)
    y -= 4
    msg(84, 96, y, "14a. Notification poussee vers l'application mobile",
        kind='return', color=COL_SUCCESS)
    y -= 3.5
    msg(34, 18, y, "15a. Confirme la validation au chef d'unite",
        kind='return', color=COL_ACCENT)
    y -= 3.5
    msg(18, 5, y, "16a. Affiche 'Demande validee' et rafraichit la liste",
        kind='return', color=COL_PRIMARY)

    # --- Separateur ---
    y -= 4
    ax.plot([14, 96], [y + 1.5, y + 1.5], color=COL_PRIMARY, lw=1.2, linestyle=':')
    ax.text(55, y + 0.8, "[cas 2 : un ou plusieurs conflits d'effectif detectes]",
            ha='center', fontsize=11, fontweight='bold', color=COL_DANGER)

    # --- Cas 2 : conflit ---
    y -= 4
    msg(51, 34, y, "10b. Signale les journees en conflit et\nles agents concernes",
        kind='return', color='#00838F')
    y -= 4
    msg(34, 18, y, "11b. Refuse la validation et propose de recourir\nau coulissement (decaler le conge)",
        kind='return', color=COL_DANGER,
        note="Aucune modification en base : le conge reste 'en attente' tant qu'un coulissement n'est pas accepte")
    y -= 4.5
    msg(18, 5, y, "12b. Alerte le chef : 'Conflit d'effectif detecte -\nproposer un coulissement a l'agent'",
        kind='return', color=COL_DANGER)

    # Legende (bien en dessous du cadre alt)
    ax.text(3, -8, 'Legende :', fontsize=12, fontweight='bold', color=COL_PRIMARY)
    ax.plot([13, 18], [-8, -8], color='black', lw=1.8)
    ax.text(19, -8, "Message synchrone (attente d'une reponse)", fontsize=10.5)
    ax.plot([55, 60], [-8, -8], color='black', lw=1.8, linestyle='--')
    ax.text(61, -8, 'Reponse (retour au demandeur)', fontsize=10.5)
    ax.text(3, -10.5, "alt = branche conditionnelle : un seul des deux chemins est execute selon le resultat de la verification precedente",
            fontsize=10, color=COL_MUTED, style='italic')

    out = os.path.join(HERE, '5_diagramme_de_sequence_validation_conge.png')
    plt.savefig(out, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f'[OK] {out}')


if __name__ == '__main__':
    diagramme_cas_utilisation()
    diagramme_classes()
    diagramme_deploiement()
    sequence_inscription()
    sequence_validation_conge()
    print('\nTous les diagrammes generes.')

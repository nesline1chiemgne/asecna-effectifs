"""Diagramme de classes ASECNA - version finale avec :
- IDs sur toutes les classes
- Toutes les methodes reelles de l'application
- SoldeConge place a cote d'Employe pour eviter les collisions
"""
import subprocess

DOT = r"""
digraph ClassesASECNA {
    graph [
        rankdir=TB,
        splines=ortho,
        nodesep=0.7,
        ranksep=1.1,
        bgcolor=white,
        fontname="Helvetica",
        pad=0.4,
        label="\n\nDIAGRAMME DE CLASSES\nEntites metier du progiciel ASECNA",
        labelloc=t,
        fontsize=26
    ];
    node [ shape=none, fontname="Helvetica", fontsize=15, color=black ];
    edge [
        color=black,
        fontname="Helvetica",
        fontsize=15,
        arrowhead=none,
        penwidth=1.8
    ];

    // =========================================================
    // 9 CLASSES avec IDs + methodes completes
    // =========================================================
    Unite [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>Unite</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- nom : String<BR ALIGN="LEFT"/>- effectif_cible : Entier<BR ALIGN="LEFT"/>- effectif_minimum : Entier<BR ALIGN="LEFT"/>- horaires_type : String<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ effectif_disponible(date) : Entier<BR ALIGN="LEFT"/>+ a_un_conflit(date) : Booleen<BR ALIGN="LEFT"/>+ agents_actifs() : Employe[]<BR ALIGN="LEFT"/>+ agents_en_conge(date) : Employe[]<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    Employe [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>Employe</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- matricule : String<BR ALIGN="LEFT"/>- nom : String<BR ALIGN="LEFT"/>- prenom : String<BR ALIGN="LEFT"/>- username : String<BR ALIGN="LEFT"/>- mot_de_passe : String<BR ALIGN="LEFT"/>- role : String<BR ALIGN="LEFT"/>- poste : String<BR ALIGN="LEFT"/>- regime_travail : String<BR ALIGN="LEFT"/>- date_embauche : Date<BR ALIGN="LEFT"/>- is_active : Booleen<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ s_authentifier(login, mdp) : Jeton<BR ALIGN="LEFT"/>+ se_deconnecter() : void<BR ALIGN="LEFT"/>+ nom_complet() : String<BR ALIGN="LEFT"/>+ est_chef_unite() : Booleen<BR ALIGN="LEFT"/>+ est_agent_quart() : Booleen<BR ALIGN="LEFT"/>+ heures_semaine(sem) : Decimal<BR ALIGN="LEFT"/>+ solde_conges_annee(annee) : Decimal<BR ALIGN="LEFT"/>+ competences_expirantes() : Competence[]<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    DemandeConge [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>DemandeConge</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- type_absence : String<BR ALIGN="LEFT"/>- categorie : String<BR ALIGN="LEFT"/>- date_debut : Date<BR ALIGN="LEFT"/>- date_fin : Date<BR ALIGN="LEFT"/>- jours_decomptes : Decimal<BR ALIGN="LEFT"/>- motif : Texte<BR ALIGN="LEFT"/>- statut : String<BR ALIGN="LEFT"/>- motif_refus : Texte<BR ALIGN="LEFT"/>- justificatif_url : String<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ soumettre() : void<BR ALIGN="LEFT"/>+ valider(chef) : void<BR ALIGN="LEFT"/>+ refuser(motif) : void<BR ALIGN="LEFT"/>+ annuler() : void<BR ALIGN="LEFT"/>+ calculer_jours() : Decimal<BR ALIGN="LEFT"/>+ verifier_chevauchement() : Booleen<BR ALIGN="LEFT"/>+ est_conge_annuel() : Booleen<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    SoldeConge [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>SoldeConge</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- annee : Entier<BR ALIGN="LEFT"/>- solde_acquis : Decimal<BR ALIGN="LEFT"/>- solde_pris : Decimal<BR ALIGN="LEFT"/>- solde_restant : Decimal<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ debiter(jours) : void<BR ALIGN="LEFT"/>+ crediter(jours) : void<BR ALIGN="LEFT"/>+ solde_disponible() : Decimal<BR ALIGN="LEFT"/>+ reinitialiser_annee() : void<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    Mission [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>Mission</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- motif : String<BR ALIGN="LEFT"/>- lieu : String<BR ALIGN="LEFT"/>- date_debut : Date<BR ALIGN="LEFT"/>- date_fin : Date<BR ALIGN="LEFT"/>- statut : String<BR ALIGN="LEFT"/>- cout_estime : Decimal<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ planifier() : void<BR ALIGN="LEFT"/>+ cloturer() : void<BR ALIGN="LEFT"/>+ annuler() : void<BR ALIGN="LEFT"/>+ verifier_chevauchement() : Booleen<BR ALIGN="LEFT"/>+ duree_jours() : Entier<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    Competence [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>Competence</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- code : String<BR ALIGN="LEFT"/>- libelle : String<BR ALIGN="LEFT"/>- date_obtention : Date<BR ALIGN="LEFT"/>- date_expiration : Date<BR ALIGN="LEFT"/>- niveau : String<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ est_valide() : Booleen<BR ALIGN="LEFT"/>+ est_expiree() : Booleen<BR ALIGN="LEFT"/>+ jours_avant_expiration() : Entier<BR ALIGN="LEFT"/>+ renouveler(nouvelle_date) : void<BR ALIGN="LEFT"/>+ niveau_alerte() : String<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    Maladie [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>Maladie</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- date_debut : Date<BR ALIGN="LEFT"/>- date_fin_prevue : Date<BR ALIGN="LEFT"/>- numero_certificat : String<BR ALIGN="LEFT"/>- statut : String<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ declarer() : void<BR ALIGN="LEFT"/>+ cloturer(date) : void<BR ALIGN="LEFT"/>+ prolonger(date_fin) : void<BR ALIGN="LEFT"/>+ interrompt_conge() : Booleen<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    Coulissement [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>Coulissement</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- date_critique : Date<BR ALIGN="LEFT"/>- effectif_prevu : Entier<BR ALIGN="LEFT"/>- date_debut_proposee : Date<BR ALIGN="LEFT"/>- date_fin_proposee : Date<BR ALIGN="LEFT"/>- decalage_jours : Entier<BR ALIGN="LEFT"/>- statut : String<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ detecter() : void<BR ALIGN="LEFT"/>+ proposer(nouvelle_date) : void<BR ALIGN="LEFT"/>+ accepter() : void<BR ALIGN="LEFT"/>+ refuser(motif) : void<BR ALIGN="LEFT"/>+ calculer_decalage() : Entier<BR ALIGN="LEFT"/>+ notifier_agent() : void<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    Notification [label=<
      <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" BGCOLOR="white">
        <TR><TD><B>Notification</B></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">- id : Entier<BR ALIGN="LEFT"/>- type : String<BR ALIGN="LEFT"/>- titre : String<BR ALIGN="LEFT"/>- contenu : Texte<BR ALIGN="LEFT"/>- lue : Booleen<BR ALIGN="LEFT"/>- date_envoi : DateTime<BR ALIGN="LEFT"/></TD></TR><HR/>
        <TR><TD ALIGN="LEFT">+ envoyer() : void<BR ALIGN="LEFT"/>+ marquer_lue() : void<BR ALIGN="LEFT"/>+ mettre_en_favori() : void<BR ALIGN="LEFT"/>+ diffuser(user) : void<BR ALIGN="LEFT"/></TD></TR>
      </TABLE>
    >];

    // =========================================================
    // RELATIONS (traits epais, verbes metier)
    // =========================================================
    Unite -> Employe [arrowtail=odiamond, dir=back,
                      taillabel="1", headlabel="3..*", label="  affecte"];

    Employe -> DemandeConge [taillabel="1", headlabel="0..*", label="  soumet"];
    Employe -> SoldeConge   [taillabel="1", headlabel="1..*", label="  possede"];
    Employe -> Mission      [taillabel="1", headlabel="0..*", label="  effectue"];
    Employe -> Competence   [taillabel="1", headlabel="1..*", label="  detient"];
    Employe -> Maladie      [taillabel="1", headlabel="0..*", label="  declare"];
    Employe -> Notification [taillabel="1", headlabel="0..*", label="  recoit"];

    DemandeConge -> Coulissement [taillabel="1", headlabel="0..1",
                                  label="  declenche"];

    // Layout - SoldeConge a cote d'Employe (meme rang)
    { rank=same; Unite; }
    { rank=same; Employe; SoldeConge; }
    { rank=same; DemandeConge; Mission; Competence; Maladie; Notification; }
    { rank=same; Coulissement; }
}
"""

DOT_PATH = ('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
            'diagrammes UML/scripts/classes.dot')
OUT_PATH = ('/sessions/gifted-wonderful-newton/mnt/Projet Soutenance/'
            'diagrammes UML/2_diagramme_de_classes.png')

with open(DOT_PATH, 'w', encoding='utf-8') as f:
    f.write(DOT)

subprocess.run(['dot', '-Tpng', '-Gdpi=180', DOT_PATH, '-o', OUT_PATH],
               check=True)
print('OK:', OUT_PATH)

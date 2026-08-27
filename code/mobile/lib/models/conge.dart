/// Demande de conge - reflete strictement le contrat de LeaveRequestSerializer.
///
/// Le champ [statut] est celui calcule dynamiquement cote backend :
///   - TERMINEE   : date_fin < today
///   - EN_CONGE   : date_debut <= today <= date_fin
///   - VALIDEE    : date_debut > today
///   - EN_ATTENTE_CHEF / EN_ATTENTE_RH / REJETEE / PROPOSITION_COULISSEMENT / ANNULEE
class Conge {
  final int id;
  final String employeeNom;
  final String matricule;
  final String typeCongeLibelle;
  final DateTime dateDebut;
  final DateTime dateFin;
  final double nbJours;
  final String statut; // UPPER, calcule cote backend (statut effectif)
  final String? statutDb;
  final String? motif;
  final String? motifRefus;

  Conge({
    required this.id,
    required this.employeeNom,
    required this.matricule,
    required this.typeCongeLibelle,
    required this.dateDebut,
    required this.dateFin,
    required this.nbJours,
    required this.statut,
    this.statutDb,
    this.motif,
    this.motifRefus,
  });

  factory Conge.fromJson(Map<String, dynamic> j) => Conge(
        id: (j['id'] as num).toInt(),
        employeeNom: (j['employee_nom'] ?? '') as String,
        matricule: (j['matricule'] ?? '') as String,
        typeCongeLibelle: (j['type_conge_display'] ?? j['leave_type_libelle'] ?? '') as String,
        dateDebut: DateTime.parse(j['date_debut'] as String),
        dateFin: DateTime.parse(j['date_fin'] as String),
        nbJours: double.tryParse('${j['nb_jours'] ?? j['jours_decomptes'] ?? 0}') ?? 0,
        statut: (j['statut'] ?? 'EN_ATTENTE_CHEF') as String,
        statutDb: j['statut_db'] as String?,
        motif: j['motif'] as String?,
        motifRefus: j['motif_refus'] as String?,
      );

  /// Libelle FR pour l'affichage badge (aligne avec CongesPage.tsx).
  String get statutLabel {
    switch (statut) {
      case 'EN_ATTENTE_CHEF':
        return 'En attente chef';
      case 'EN_ATTENTE_RH':
        return 'En attente RH';
      case 'VALIDEE':
        return 'Validée';
      case 'EN_CONGE':
      case 'EN_COURS':
        return 'En cours';
      case 'TERMINEE':
        return 'Terminé';
      case 'REJETEE':
      case 'REFUSEE':
        return 'Rejetée';
      case 'PROPOSITION_COULISSEMENT':
        return 'Coulissement';
      case 'ANNULEE':
        return 'Annulé';
      default:
        return statut;
    }
  }

  bool get estTermine => statut == 'TERMINEE';
  bool get estEnCours => statut == 'EN_CONGE' || statut == 'EN_COURS';
  bool get estAVenir => statut == 'VALIDEE';
  bool get estEnAttente => statut.startsWith('EN_ATTENTE');
  bool get estRejete => statut == 'REJETEE' || statut == 'REFUSEE';
}

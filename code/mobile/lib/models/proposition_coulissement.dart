/// Proposition de coulissement (report/décalage d'un congé pour résoudre
/// un conflit d'effectif détecté par l'IA).
class PropositionCoulissement {
  final int id;
  final String employeeNom;
  final String matricule;
  final DateTime dateDebutInitiale;
  final DateTime dateFinInitiale;
  final DateTime dateDebutProposee;
  final DateTime dateFinProposee;
  final String motif;
  final String statut; // EN_ATTENTE / ACCEPTEE / REFUSEE
  final String? justification;
  final DateTime dateCreation;

  PropositionCoulissement({
    required this.id,
    required this.employeeNom,
    required this.matricule,
    required this.dateDebutInitiale,
    required this.dateFinInitiale,
    required this.dateDebutProposee,
    required this.dateFinProposee,
    required this.motif,
    required this.statut,
    this.justification,
    required this.dateCreation,
  });

  factory PropositionCoulissement.fromJson(Map<String, dynamic> j) =>
      PropositionCoulissement(
        id: (j['id'] as num).toInt(),
        employeeNom:
            (j['employee_nom'] ?? j['employee_display'] ?? '') as String,
        matricule: (j['matricule'] ?? '') as String,
        dateDebutInitiale: DateTime.parse(j['date_debut_initiale'] as String),
        dateFinInitiale: DateTime.parse(j['date_fin_initiale'] as String),
        dateDebutProposee: DateTime.parse(j['date_debut_proposee'] as String),
        dateFinProposee: DateTime.parse(j['date_fin_proposee'] as String),
        // Backend expose `message_chef` (le message du chef d'unite qui
        // justifie la proposition). Fallback sur motif/justification_ia
        // pour compat avec d'anciens contrats.
        motif: (j['message_chef'] ??
                j['motif'] ??
                j['justification_ia'] ??
                '') as String,
        statut: (j['statut'] ?? 'EN_ATTENTE').toString().toUpperCase(),
        justification: j['justification_ia'] as String?,
        // Backend expose `date_envoi` (PropositionCoulissement.date_envoi
        // = auto_now_add). Fallback sur date_creation / created_at.
        dateCreation: DateTime.tryParse(
                (j['date_envoi'] ?? j['date_creation'] ?? j['created_at'] ?? '')
                    .toString()) ??
            DateTime.now(),
      );

  bool get estEnAttente => statut == 'EN_ATTENTE';
  bool get estAcceptee => statut == 'ACCEPTEE';
  bool get estRefusee => statut == 'REFUSEE';

  String get statutLabel {
    switch (statut) {
      case 'EN_ATTENTE':
        return 'En attente';
      case 'ACCEPTEE':
        return 'Acceptée';
      case 'REFUSEE':
        return 'Refusée';
      case 'ANNULEE':
        return 'Annulée';
      default:
        return statut;
    }
  }
}

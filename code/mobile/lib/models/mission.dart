/// Mission - statut dynamique aligne avec MissionSerializer :
///   - date_fin < today                        -> TERMINEE
///   - date_debut <= today <= date_fin         -> EN_COURS
///   - date_debut > today (statut BDD validee) -> VALIDEE (a venir)
class Mission {
  final int id;
  final String employeeNom;
  final String motif;
  final String lieu;
  final DateTime dateDebut;
  final DateTime dateFin;
  final String statut; // UPPER
  final String? statutDb;
  final double? coutEstime;

  Mission({
    required this.id,
    required this.employeeNom,
    required this.motif,
    required this.lieu,
    required this.dateDebut,
    required this.dateFin,
    required this.statut,
    this.statutDb,
    this.coutEstime,
  });

  factory Mission.fromJson(Map<String, dynamic> j) => Mission(
        id: (j['id'] as num).toInt(),
        employeeNom: (j['employee_nom'] ?? j['agent_nom'] ?? '') as String,
        motif: (j['objet'] ?? j['motif'] ?? '') as String,
        lieu: (j['destination'] ?? j['lieu_arrivee'] ?? j['lieu'] ?? '') as String,
        dateDebut: DateTime.parse(j['date_debut'] as String),
        dateFin: DateTime.parse(j['date_fin'] as String),
        statut: (j['statut'] ?? 'EN_ATTENTE') as String,
        statutDb: j['statut_db'] as String?,
        coutEstime: j['cout_estime'] == null
            ? null
            : double.tryParse('${j['cout_estime']}'),
      );

  String get statutLabel {
    switch (statut) {
      case 'BROUILLON':
        return 'Brouillon';
      case 'EN_ATTENTE':
        return 'En attente';
      case 'VALIDEE':
        return 'Validée';
      case 'REFUSEE':
        return 'Refusée';
      case 'EN_COURS':
        return 'En cours';
      case 'TERMINEE':
        return 'Terminée';
      case 'ANNULEE':
        return 'Annulée';
      default:
        return statut;
    }
  }

  bool get estTermine => statut == 'TERMINEE';
  bool get estEnCours => statut == 'EN_COURS';
  bool get estAVenir => statut == 'VALIDEE';
}

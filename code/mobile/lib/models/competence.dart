/// Compétence / certification d'un agent ASECNA (OACI, CNS, ATS...).
class Competence {
  final int id;
  final String employeeNom;
  final String matricule;
  final String skillLibelle;
  final String skillCode;
  final DateTime dateObtention;
  final DateTime? dateExpiration;
  final String? niveau;

  Competence({
    required this.id,
    required this.employeeNom,
    required this.matricule,
    required this.skillLibelle,
    required this.skillCode,
    required this.dateObtention,
    this.dateExpiration,
    this.niveau,
  });

  factory Competence.fromJson(Map<String, dynamic> j) => Competence(
        id: (j['id'] as num).toInt(),
        employeeNom: (j['employee_nom'] ?? '') as String,
        matricule: (j['matricule'] ?? '') as String,
        skillLibelle:
            (j['type_competence_display'] ??
                j['skill_libelle'] ??
                j['skill_nom'] ??
                j['libelle'] ??
                '') as String,
        skillCode: (j['type_competence'] ??
                j['skill_code'] ??
                j['code'] ??
                '') as String,
        dateObtention: DateTime.tryParse(j['date_obtention']?.toString() ?? '') ??
            DateTime.now(),
        dateExpiration: j['date_expiration'] == null
            ? null
            : DateTime.tryParse(j['date_expiration'].toString()),
        niveau: j['niveau'] as String?,
      );

  /// Nombre de jours restants avant expiration. null si pas d'expiration.
  int? get joursAvantExpiration {
    if (dateExpiration == null) return null;
    return dateExpiration!.difference(DateTime.now()).inDays;
  }

  bool get estExpiree {
    if (dateExpiration == null) return false;
    return dateExpiration!.isBefore(DateTime.now());
  }

  /// Alerte selon l'echeance : rouge <=15j, orange <=30j, jaune <=90j, vert au-dela
  String get niveauAlerte {
    final j = joursAvantExpiration;
    if (j == null) return 'NEUTRE';
    if (j < 0) return 'EXPIREE';
    if (j <= 15) return 'CRITIQUE';
    if (j <= 30) return 'URGENT';
    if (j <= 90) return 'BIENTOT';
    return 'OK';
  }
}

/// Solde de conge annuel/exceptionnel/... pour l'annee en cours.
class Solde {
  final int id;
  final String typeCongeLibelle;
  final int annee;
  final double soldeAcquis;
  final double soldePris;
  final double soldeRestant;

  Solde({
    required this.id,
    required this.typeCongeLibelle,
    required this.annee,
    required this.soldeAcquis,
    required this.soldePris,
    required this.soldeRestant,
  });

  factory Solde.fromJson(Map<String, dynamic> j) => Solde(
        id: (j['id'] as num).toInt(),
        typeCongeLibelle: (j['leave_type_libelle'] ?? '') as String,
        annee: (j['annee'] as num).toInt(),
        soldeAcquis: double.tryParse('${j['solde_acquis'] ?? 0}') ?? 0,
        soldePris: double.tryParse('${j['solde_pris'] ?? 0}') ?? 0,
        soldeRestant: double.tryParse('${j['solde_restant'] ?? 0}') ?? 0,
      );

  double get pourcentagePris =>
      soldeAcquis == 0 ? 0 : (soldePris / soldeAcquis).clamp(0, 1);
}

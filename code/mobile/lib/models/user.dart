/// Utilisateur connecte (agent ASECNA).
///
/// Le backend expose desormais les champs employe (matricule, unite,
/// regime, poste, telephone, date_embauche) AU TOP-LEVEL du UserSerializer.
/// On garde un fallback sur [j['employee']] au cas ou l'ancien contrat
/// soit servi (compat).
class AppUser {
  final int id;
  final String username;
  final String nom;
  final String prenom;
  final String nomComplet;
  final String email;
  final String role;
  final String roleDisplay;
  final int? employeeId;
  final String? matricule;
  final String? telephone;
  final int? uniteId;
  final String? uniteNom;
  final String? regimeTravail; // 'BUREAU' ou 'QUART'
  final String? poste;
  final String? dateEmbauche;
  final String? dateJoined;

  AppUser({
    required this.id,
    required this.username,
    required this.nom,
    required this.prenom,
    required this.nomComplet,
    required this.email,
    required this.role,
    required this.roleDisplay,
    this.employeeId,
    this.matricule,
    this.telephone,
    this.uniteId,
    this.uniteNom,
    this.regimeTravail,
    this.poste,
    this.dateEmbauche,
    this.dateJoined,
  });

  factory AppUser.fromJson(Map<String, dynamic> j) {
    final emp = j['employee'] as Map<String, dynamic>?;
    final nom = (j['nom'] ?? '') as String;
    final prenom = (j['prenom'] ?? '') as String;
    final nomComplet = (j['nom_complet'] ?? '$prenom $nom').toString().trim();
    return AppUser(
      id: (j['id'] as num).toInt(),
      username: (j['username'] ?? '') as String,
      nom: nom,
      prenom: prenom,
      nomComplet: nomComplet,
      email: (j['email'] ?? '') as String,
      role: (j['role'] ?? 'EMPLOYE') as String,
      roleDisplay: (j['role_display'] ?? j['role'] ?? 'Employé') as String,
      employeeId:
          _asInt(j['employee_id']) ?? _asInt(emp?['id']),
      matricule:
          (j['matricule'] ?? emp?['matricule']) as String?,
      telephone:
          (j['telephone'] ?? emp?['telephone']) as String?,
      uniteId: _asInt(j['unite_id']) ?? _asInt(emp?['unite_id']),
      uniteNom:
          (j['unite_nom'] ?? emp?['unite_nom']) as String?,
      regimeTravail:
          (j['regime_travail'] ?? emp?['regime_travail']) as String?,
      poste: (j['poste'] ?? emp?['poste']) as String?,
      dateEmbauche:
          (j['date_embauche'] ?? emp?['date_embauche']) as String?,
      dateJoined: (j['date_joined']) as String?,
    );
  }

  bool get estAgentQuart => regimeTravail == 'QUART';
  bool get estChefUnite => role.toLowerCase().contains('chef');

  static int? _asInt(dynamic v) =>
      v == null ? null : (v is int ? v : int.tryParse('$v'));
}

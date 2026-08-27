import '../config/api_config.dart';
import 'api_client.dart';

/// Service metier pour les permissions exceptionnelles ASECNA
/// (mariage, naissance, deces...). Cote agent : lister ses propres
/// demandes, consulter les types disponibles, en soumettre une nouvelle.
class PermissionsService {
  final ApiClient _api;
  PermissionsService(this._api);

  /// Types de permission disponibles (mariage, naissance, deces...).
  Future<List<Map<String, dynamic>>> types() async {
    final data = await _api.getJson(ApiConfig.typesPermissionsUrl);
    return _extractList(data).cast<Map<String, dynamic>>();
  }

  /// Liste des permissions de l'agent (optionnellement filtrees par statut).
  Future<List<Map<String, dynamic>>> lister({
    int? employeeId,
    String? statut,
  }) async {
    final params = <String, String>{};
    if (employeeId != null) params['employee'] = '$employeeId';
    if (statut != null && statut.isNotEmpty) params['statut'] = statut;
    final uri = Uri.parse(ApiConfig.permissionsUrl)
        .replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    return _extractList(data).cast<Map<String, dynamic>>();
  }

  /// Cree une nouvelle demande de permission exceptionnelle.
  ///
  /// [dateEvenement]  : date de l'evenement (mariage, deces, naissance)
  /// [dateDebut]      : premier jour d'absence
  /// [dateFin]        : dernier jour d'absence
  /// [joursDecomptes] : nombre de jours effectivement decomptes
  /// [motif]          : precision facultative
  /// [justificatifUrl]: URL/nom du justificatif (photo, PDF...) si dispo
  Future<Map<String, dynamic>> creer({
    required int employeeId,
    required int permissionTypeId,
    required DateTime dateEvenement,
    required DateTime dateDebut,
    required DateTime dateFin,
    required double joursDecomptes,
    String? motif,
    String? justificatifUrl,
  }) async {
    final body = <String, dynamic>{
      'employee': employeeId,
      'permission_type': permissionTypeId,
      'date_evenement': _fmt(dateEvenement),
      'date_debut': _fmt(dateDebut),
      'date_fin': _fmt(dateFin),
      'jours_decomptes': joursDecomptes,
      if (motif != null && motif.isNotEmpty) 'motif': motif,
      if (justificatifUrl != null && justificatifUrl.isNotEmpty)
        'justificatif_url': justificatifUrl,
    };
    final data = await _api.postJson(ApiConfig.permissionsUrl, body);
    return data as Map<String, dynamic>;
  }

  /// Annule une demande en attente (self-service tant qu'elle n'est pas validee).
  Future<Map<String, dynamic>> annuler(int id) async {
    final data = await _api.patchJson(
      '${ApiConfig.permissionsUrl}$id/',
      {'statut': 'annulee'},
    );
    return data as Map<String, dynamic>;
  }

  static String _fmt(DateTime d) =>
      '${d.year.toString().padLeft(4, '0')}-'
      '${d.month.toString().padLeft(2, '0')}-'
      '${d.day.toString().padLeft(2, '0')}';

  static List _extractList(dynamic data) {
    if (data is List) return data;
    if (data is Map<String, dynamic> && data['results'] is List) {
      return data['results'] as List;
    }
    return const [];
  }
}

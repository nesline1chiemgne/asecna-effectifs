import '../config/api_config.dart';
import '../models/conge.dart';
import '../models/solde.dart';
import 'api_client.dart';

/// Service metier conges - respecte la logique dynamique du backend :
/// c'est le serializer Django qui renvoie deja le statut effectif
/// (TERMINEE/EN_CONGE/VALIDEE) selon les dates. L'app mobile n'a donc
/// AUCUN calcul a refaire : elle affiche ce que renvoie l'API.
class CongesService {
  final ApiClient _api;
  CongesService(this._api);

  /// Recupere la liste des conges. Filtre facultatif :
  ///   statut in {EN_ATTENTE_CHEF, VALIDEE, EN_CONGE, TERMINEE, REJETEE, ...}
  Future<List<Conge>> lister({int? employeeId, String? statut}) async {
    final params = <String, String>{};
    if (employeeId != null) params['employee'] = '$employeeId';
    if (statut != null && statut.isNotEmpty) params['statut'] = statut;
    final uri = Uri.parse(ApiConfig.congesUrl).replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    final list = _extractList(data);
    return list
        .whereType<Map<String, dynamic>>()
        .map(Conge.fromJson)
        .toList();
  }

  /// Cree une nouvelle demande de conge. Le backend :
  ///   - valide la regle 30j strict pour le conge annuel (code 'ANN')
  ///   - detecte les conflits d'effectif et propose du coulissement
  Future<Conge> creer({
    required int employeeId,
    required int leaveTypeId,
    required DateTime dateDebut,
    required DateTime dateFin,
    String? motif,
  }) async {
    final body = {
      'employee': employeeId,
      'leave_type': leaveTypeId,
      'date_debut': _fmt(dateDebut),
      'date_fin': _fmt(dateFin),
      if (motif != null) 'motif': motif,
    };
    final data = await _api.postJson(ApiConfig.congesUrl, body);
    return Conge.fromJson(data as Map<String, dynamic>);
  }

  /// Annule une demande (self-service agent tant qu'elle est en attente).
  Future<Conge> annuler(int id) async {
    final data = await _api.patchJson(
      '${ApiConfig.congesUrl}$id/',
      {'statut': 'annulee'},
    );
    return Conge.fromJson(data as Map<String, dynamic>);
  }

  /// Recupere les soldes de conge de l'annee courante pour l'agent.
  Future<List<Solde>> soldes({required int employeeId, int? annee}) async {
    final params = <String, String>{'employee': '$employeeId'};
    if (annee != null) params['annee'] = '$annee';
    final uri = Uri.parse(ApiConfig.soldesUrl).replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    return _extractList(data)
        .whereType<Map<String, dynamic>>()
        .map(Solde.fromJson)
        .toList();
  }

  /// Types de conges disponibles (pour peupler un dropdown).
  Future<List<Map<String, dynamic>>> types() async {
    final data = await _api.getJson(ApiConfig.typesCongesUrl);
    return _extractList(data).cast<Map<String, dynamic>>();
  }

  static String _fmt(DateTime d) =>
      '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

  static List _extractList(dynamic data) {
    if (data is List) return data;
    if (data is Map<String, dynamic> && data['results'] is List) {
      return data['results'] as List;
    }
    return const [];
  }
}

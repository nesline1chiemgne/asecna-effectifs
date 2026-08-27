import '../config/api_config.dart';
import '../models/proposition_coulissement.dart';
import 'api_client.dart';

class CoulissementService {
  final ApiClient _api;
  CoulissementService(this._api);

  Future<List<PropositionCoulissement>> listerPropositions({
    int? employeeId,
    String? statut,
  }) async {
    final params = <String, String>{};
    if (employeeId != null) params['employee'] = '$employeeId';
    if (statut != null && statut.isNotEmpty) params['statut'] = statut;
    final uri = Uri.parse(ApiConfig.propositionsUrl)
        .replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    final list = _extract(data);
    return list
        .whereType<Map<String, dynamic>>()
        .map(PropositionCoulissement.fromJson)
        .toList();
  }

  Future<PropositionCoulissement> accepter(int id) async {
    final data = await _api.postJson(
      '${ApiConfig.propositionsUrl}$id/accepter/',
      {},
    );
    return PropositionCoulissement.fromJson(data as Map<String, dynamic>);
  }

  Future<PropositionCoulissement> refuser(int id, {String? motif}) async {
    final data = await _api.postJson(
      '${ApiConfig.propositionsUrl}$id/refuser/',
      {'motif': motif ?? ''},
    );
    return PropositionCoulissement.fromJson(data as Map<String, dynamic>);
  }

  static List _extract(dynamic data) {
    if (data is List) return data;
    if (data is Map<String, dynamic> && data['results'] is List) {
      return data['results'] as List;
    }
    return const [];
  }
}

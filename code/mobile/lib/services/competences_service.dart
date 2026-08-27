import '../config/api_config.dart';
import '../models/competence.dart';
import 'api_client.dart';

class CompetencesService {
  final ApiClient _api;
  CompetencesService(this._api);

  Future<List<Competence>> lister({int? employeeId}) async {
    final params = <String, String>{};
    if (employeeId != null) params['employee'] = '$employeeId';
    final uri = Uri.parse(ApiConfig.competencesUrl)
        .replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    return _extract(data)
        .whereType<Map<String, dynamic>>()
        .map(Competence.fromJson)
        .toList();
  }

  Future<List<Competence>> expirantes({int? employeeId}) async {
    final params = <String, String>{};
    if (employeeId != null) params['employee'] = '$employeeId';
    final uri = Uri.parse(ApiConfig.competencesExpirantesUrl)
        .replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    return _extract(data)
        .whereType<Map<String, dynamic>>()
        .map(Competence.fromJson)
        .toList();
  }

  static List _extract(dynamic data) {
    if (data is List) return data;
    if (data is Map<String, dynamic> && data['results'] is List) {
      return data['results'] as List;
    }
    return const [];
  }
}

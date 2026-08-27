import '../config/api_config.dart';
import '../models/mission.dart';
import 'api_client.dart';

class MissionsService {
  final ApiClient _api;
  MissionsService(this._api);

  Future<List<Mission>> lister({int? employeeId, String? statut}) async {
    final params = <String, String>{};
    if (employeeId != null) params['employee'] = '$employeeId';
    if (statut != null && statut.isNotEmpty) params['statut'] = statut;
    final uri = Uri.parse(ApiConfig.missionsUrl).replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    final list = _extract(data);
    return list.whereType<Map<String, dynamic>>().map(Mission.fromJson).toList();
  }

  static List _extract(dynamic data) {
    if (data is List) return data;
    if (data is Map<String, dynamic> && data['results'] is List) {
      return data['results'] as List;
    }
    return const [];
  }
}

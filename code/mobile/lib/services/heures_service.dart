import '../config/api_config.dart';
import 'api_client.dart';

class HeuresService {
  final ApiClient _api;
  HeuresService(this._api);

  Future<Map<String, dynamic>> semaineCourante() async {
    final data = await _api.getJson(
        '${ApiConfig.backendBaseUrl}/api/heures/me/semaine/');
    if (data is Map<String, dynamic>) return data;
    return const {};
  }

  Future<Map<String, dynamic>> moisCourant() async {
    final data = await _api.getJson(
        '${ApiConfig.backendBaseUrl}/api/heures/me/mois/');
    if (data is Map<String, dynamic>) return data;
    return const {};
  }
}

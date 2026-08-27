import '../config/api_config.dart';
import '../models/notification.dart';
import 'api_client.dart';

class NotificationsService {
  final ApiClient _api;
  NotificationsService(this._api);

  Future<List<AppNotification>> lister({bool? onlyUnread}) async {
    final params = <String, String>{};
    if (onlyUnread == true) params['lue'] = 'false';
    final uri = Uri.parse(ApiConfig.notificationsUrl)
        .replace(queryParameters: params);
    final data = await _api.getJson(uri.toString());
    return _extract(data)
        .whereType<Map<String, dynamic>>()
        .map(AppNotification.fromJson)
        .toList();
  }

  Future<void> marquerLue(int id) async {
    await _api.postJson('${ApiConfig.notificationsUrl}$id/marquer_lue/', {});
  }

  Future<void> toggleFavori(int id) async {
    await _api.postJson('${ApiConfig.notificationsUrl}$id/toggle_favori/', {});
  }

  Future<void> marquerToutesLues() async {
    await _api.postJson(
        '${ApiConfig.notificationsUrl}marquer_toutes_lues/', {});
  }

  static List _extract(dynamic data) {
    if (data is List) return data;
    if (data is Map<String, dynamic> && data['results'] is List) {
      return data['results'] as List;
    }
    return const [];
  }
}

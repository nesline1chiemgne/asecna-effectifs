import '../config/api_config.dart';
import 'api_client.dart';

/// Service du chatbot a menu guide (V2 juillet 2026).
///
/// Deux endpoints backend :
///   GET  /api/chatbot/questions/  -> catalogue des 15 questions
///   POST /api/chatbot/ask/        -> execute un handler
///
/// Le microservice FastAPI (port 8001) n'est plus utilise ici : tout
/// passe par Django.
class ChatbotService {
  final ApiClient _api;
  ChatbotService(this._api);

  String get _baseUrl => '${ApiConfig.backendBaseUrl}/api/chatbot';

  /// Recupere le catalogue des 15 questions groupees par categorie.
  /// Retourne la Map JSON telle quelle (parsee dans l'ecran).
  Future<Map<String, dynamic>> getQuestions() async {
    final data = await _api.getJson('$_baseUrl/questions/');
    if (data is Map<String, dynamic>) return data;
    return const {};
  }

  /// Envoie une question predefinie identifiee par [code] et retourne
  /// {code, question, categorie, answer, data, timestamp}.
  Future<Map<String, dynamic>> ask(String code, {Map<String, dynamic>? params}) async {
    final data = await _api.postJson('$_baseUrl/ask/', {
      'code': code,
      'params': params ?? const {},
    });
    if (data is Map<String, dynamic>) return data;
    return const {};
  }
}

import 'package:flutter/foundation.dart';

/// Configuration centralisee de l'API backend Django.
///
/// Adaptation automatique du baseUrl selon la plateforme (sans dart:io
/// pour rester compatible Flutter Web).
///
///   - Web (Chrome/Edge)  -> http://localhost:8000
///   - Android emulateur  -> http://10.0.2.2:8000   (loopback host)
///   - iOS simulateur     -> http://localhost:8000
///   - Device physique    -> http://[physicalDeviceHost]:8000
class ApiConfig {
  ApiConfig._();

  static const int backendPort = 8000;

  /// IP LAN du poste de developpement pour tester sur smartphone reel
  /// connecte au meme WiFi. A remplacer par ex. 192.168.1.42.
  static const String physicalDeviceHost = '192.168.20.95';

  static String get backendBaseUrl {
    if (kIsWeb) {
      return 'http://localhost:$backendPort';
    }
    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
        // Device physique avec adb reverse tcp:8000 tcp:8000
        return 'http://localhost:$backendPort';
      case TargetPlatform.iOS:
        return 'http://localhost:$backendPort';
      default:
        // Windows / macOS / Linux desktop
        return 'http://$physicalDeviceHost:$backendPort';
    }
  }

  // Note V2 (juillet 2026) : le microservice FastAPI (port 8001) est
  // conserve dans le code source comme perspective d'evolution vers un
  // LLM (Llama 3.3 via Groq). Il n'est plus utilise dans cette version :
  // le chatbot est desormais un menu guide integre au backend Django.

  // ---------- Endpoints ----------
  static String get loginUrl => '$backendBaseUrl/api/auth/login/';
  static String get refreshUrl => '$backendBaseUrl/api/auth/refresh/';
  static String get meUrl => '$backendBaseUrl/api/auth/me/';
  static String get registerUrl => '$backendBaseUrl/api/auth/register/';
  static String get forgotPasswordUrl =>
      '$backendBaseUrl/api/auth/forgot-password/';

  static String get congesUrl => '$backendBaseUrl/api/conges/';
  static String get soldesUrl => '$backendBaseUrl/api/conges/soldes/';
  static String get typesCongesUrl => '$backendBaseUrl/api/conges/types/';

  static String get missionsUrl => '$backendBaseUrl/api/missions/';
  static String get permissionsUrl => '$backendBaseUrl/api/horaires/permissions/';
  static String get typesPermissionsUrl =>
      '$backendBaseUrl/api/horaires/permission-types/';
  // Conges maladie : NON exposes cote agent mobile. Un agent ne peut PAS
  // se declarer en maladie lui-meme ; il doit fournir un certificat medical
  // a son chef d'unite qui declarera l'absence via l'application web.
  // (Le backend refuse la creation depuis un compte EMPLOYE avec un 403.)

  static String get notificationsUrl => '$backendBaseUrl/api/notifications/';

  // Coulissement (report/decalage de conges pour resoudre un conflit d'effectif)
  static String get propositionsUrl =>
      '$backendBaseUrl/api/coulissement/propositions/';
  static String get conflitsUrl =>
      '$backendBaseUrl/api/coulissement/conflits/';

  // Competences / certifications OACI
  static String get competencesUrl => '$backendBaseUrl/api/competences/';
  static String get competencesExpirantesUrl =>
      '$backendBaseUrl/api/competences/expirantes/';
}

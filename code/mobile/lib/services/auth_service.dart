import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import '../models/user.dart';

/// Service d'authentification JWT (SimpleJWT cote Django).
/// Endpoint login = TokenObtainPairView => {access, refresh}.
/// L'utilisateur est recupere via un second appel GET /api/auth/me/.
class AuthService extends ChangeNotifier {
  final _storage = const FlutterSecureStorage();

  static const _kAccess = 'jwt_access';
  static const _kRefresh = 'jwt_refresh';
  static const _kUserJson = 'user_json';

  AppUser? _user;
  String? _accessToken;
  bool _initialized = false;

  AppUser? get user => _user;
  String? get accessToken => _accessToken;
  bool get isAuthenticated => _accessToken != null && _user != null;
  bool get initialized => _initialized;

  Future<void> bootstrap() async {
    try {
      _accessToken = await _storage.read(key: _kAccess);
      final userStr = await _storage.read(key: _kUserJson);
      if (userStr != null && _accessToken != null) {
        _user = AppUser.fromJson(jsonDecode(userStr) as Map<String, dynamic>);
      }
    } catch (_) {
      _user = null;
      _accessToken = null;
    }
    _initialized = true;
    notifyListeners();
  }

  Future<String?> login(String username, String password) async {
    try {
      final resp = await http
          .post(
            Uri.parse(ApiConfig.loginUrl),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'username': username, 'password': password}),
          )
          .timeout(const Duration(seconds: 15));

      if (resp.statusCode != 200) {
        try {
          final body = jsonDecode(resp.body) as Map<String, dynamic>;
          return body['detail']?.toString() ??
              body['non_field_errors']?.toString() ??
              'Identifiants invalides';
        } catch (_) {
          return 'Erreur ${resp.statusCode}';
        }
      }

      final data = jsonDecode(resp.body) as Map<String, dynamic>;
      _accessToken = data['access'] as String?;
      final refresh = data['refresh'] as String?;
      if (_accessToken == null) return 'Reponse serveur invalide (pas de token)';

      await _storage.write(key: _kAccess, value: _accessToken);
      if (refresh != null) await _storage.write(key: _kRefresh, value: refresh);

      // Recuperer le profil user via /me/
      final meResp = await http.get(
        Uri.parse(ApiConfig.meUrl),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $_accessToken',
        },
      ).timeout(const Duration(seconds: 15));

      if (meResp.statusCode != 200) {
        return 'Impossible de recuperer le profil (${meResp.statusCode})';
      }
      final userJson = jsonDecode(meResp.body) as Map<String, dynamic>;
      _user = AppUser.fromJson(userJson);
      await _storage.write(key: _kUserJson, value: jsonEncode(userJson));

      notifyListeners();
      return null;
    } catch (e) {
      return 'Impossible de contacter le serveur: $e';
    }
  }

  Future<void> logout() async {
    _accessToken = null;
    _user = null;
    await _storage.delete(key: _kAccess);
    await _storage.delete(key: _kRefresh);
    await _storage.delete(key: _kUserJson);
    notifyListeners();
  }

  /// Recharge le profil user depuis /me/ (utile si le user est perdu apres
  /// une mise a jour du modele AppUser).
  Future<bool> reloadUser() async {
    if (_accessToken == null) return false;
    try {
      final resp = await http.get(
        Uri.parse(ApiConfig.meUrl),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $_accessToken',
        },
      ).timeout(const Duration(seconds: 10));
      if (resp.statusCode != 200) return false;
      final userJson = jsonDecode(resp.body) as Map<String, dynamic>;
      _user = AppUser.fromJson(userJson);
      await _storage.write(key: _kUserJson, value: jsonEncode(userJson));
      notifyListeners();
      return true;
    } catch (_) {
      return false;
    }
  }

  Future<bool> refresh() async {
    final refreshTok = await _storage.read(key: _kRefresh);
    if (refreshTok == null) return false;
    try {
      final resp = await http.post(
        Uri.parse(ApiConfig.refreshUrl),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'refresh': refreshTok}),
      );
      if (resp.statusCode != 200) return false;
      final data = jsonDecode(resp.body) as Map<String, dynamic>;
      _accessToken = data['access'] as String?;
      if (_accessToken == null) return false;
      await _storage.write(key: _kAccess, value: _accessToken);
      notifyListeners();
      return true;
    } catch (_) {
      return false;
    }
  }
}

import 'dart:convert';
import 'package:http/http.dart' as http;
import 'auth_service.dart';

/// Client HTTP centralise avec injection automatique du Bearer JWT
/// et refresh transparent sur 401.
class ApiClient {
  final AuthService auth;
  ApiClient(this.auth);

  Map<String, String> _headers({bool withAuth = true}) {
    final h = <String, String>{'Content-Type': 'application/json'};
    if (withAuth && auth.accessToken != null) {
      h['Authorization'] = 'Bearer ${auth.accessToken}';
    }
    return h;
  }

  Future<http.Response> _do(
    Future<http.Response> Function() request,
  ) async {
    final resp = await request().timeout(const Duration(seconds: 20));
    if (resp.statusCode != 401) return resp;
    // Tenter un refresh puis retry
    final ok = await auth.refresh();
    if (!ok) return resp;
    return request().timeout(const Duration(seconds: 20));
  }

  Future<dynamic> getJson(String url) async {
    final resp = await _do(() => http.get(Uri.parse(url), headers: _headers()));
    _throwIfError(resp);
    return jsonDecode(resp.body);
  }

  Future<dynamic> postJson(String url, Map<String, dynamic> body) async {
    final resp = await _do(() => http.post(
          Uri.parse(url),
          headers: _headers(),
          body: jsonEncode(body),
        ));
    _throwIfError(resp);
    return resp.body.isEmpty ? null : jsonDecode(resp.body);
  }

  Future<dynamic> patchJson(String url, Map<String, dynamic> body) async {
    final resp = await _do(() => http.patch(
          Uri.parse(url),
          headers: _headers(),
          body: jsonEncode(body),
        ));
    _throwIfError(resp);
    return resp.body.isEmpty ? null : jsonDecode(resp.body);
  }

  void _throwIfError(http.Response r) {
    if (r.statusCode >= 200 && r.statusCode < 300) return;
    String message;
    try {
      final j = jsonDecode(r.body);
      message = _extractErrorMessage(j) ?? 'Erreur ${r.statusCode}';
    } catch (_) {
      message = r.body.isNotEmpty ? r.body : 'Erreur ${r.statusCode}';
    }
    throw ApiException(r.statusCode, message);
  }

  /// Extrait un message lisible depuis une reponse d'erreur DRF.
  /// Supporte :
  ///   - {detail: '...'}
  ///   - {error: '...'}
  ///   - {non_field_errors: ['...']}
  ///   - {employee: ['This field is required.'], date_debut: ['...']}
  ///   - une simple string ou liste
  String? _extractErrorMessage(dynamic j) {
    if (j == null) return null;
    if (j is String) return j;
    if (j is List) {
      return j.map((e) => _extractErrorMessage(e) ?? '').join(' ');
    }
    if (j is Map) {
      // Priorite aux cles standard DRF
      for (final key in ['detail', 'error', 'message', 'non_field_errors']) {
        if (j.containsKey(key)) {
          final v = _extractErrorMessage(j[key]);
          if (v != null && v.isNotEmpty) return v;
        }
      }
      // Sinon : erreurs par champ -> "champ: message"
      final parts = <String>[];
      j.forEach((k, v) {
        final msg = _extractErrorMessage(v);
        if (msg != null && msg.isNotEmpty) {
          parts.add('$k: $msg');
        }
      });
      if (parts.isNotEmpty) return parts.join(' • ');
    }
    return j.toString();
  }
}

class ApiException implements Exception {
  final int status;
  final String message;
  ApiException(this.status, this.message);
  @override
  String toString() => 'ApiException($status): $message';
}

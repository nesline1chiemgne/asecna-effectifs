import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Service qui gere le mode Light/Dark de l app ASECNA Mobile.
/// Persiste le choix dans SharedPreferences (cle 'asecna_theme').
class ThemeService extends ChangeNotifier {
  static const _key = 'asecna_theme';
  ThemeMode _mode = ThemeMode.light;

  ThemeMode get mode => _mode;
  bool get isDark => _mode == ThemeMode.dark;

  Future<void> bootstrap() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final v = prefs.getString(_key);
      _mode = v == 'dark' ? ThemeMode.dark : ThemeMode.light;
    } catch (_) {}
    notifyListeners();
  }

  Future<void> toggle() async {
    _mode = _mode == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
    notifyListeners();
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_key, _mode == ThemeMode.dark ? 'dark' : 'light');
    } catch (_) {}
  }
}

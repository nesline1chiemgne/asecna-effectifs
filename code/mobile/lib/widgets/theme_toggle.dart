import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../services/theme_service.dart';
import '../theme/app_theme.dart';

/// Bouton Soleil / Lune pour basculer entre light et dark mode.
/// A placer dans l AppBar (actions).
class ThemeToggle extends StatelessWidget {
  const ThemeToggle({super.key});

  @override
  Widget build(BuildContext context) {
    final theme = context.watch<ThemeService>();
    final isDark = theme.isDark;
    return IconButton(
      tooltip: isDark ? 'Passer en mode clair' : 'Passer en mode sombre',
      icon: Icon(
        isDark ? Icons.light_mode_outlined : Icons.dark_mode_outlined,
        color: isDark ? const Color(0xFFFBBF24) : AppTheme.asecnaText,
      ),
      onPressed: () => theme.toggle(),
    );
  }
}

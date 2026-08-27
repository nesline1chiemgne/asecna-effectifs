import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

/// Badge de statut visuel (aligne avec le composant Badge du frontend web).
class StatutBadge extends StatelessWidget {
  final String statut;
  final String? label;
  const StatutBadge({super.key, required this.statut, this.label});

  @override
  Widget build(BuildContext context) {
    final color = AppTheme.badgeColor(statut);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.15),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: color.withValues(alpha: 0.4)),
      ),
      child: Text(
        label ?? statut,
        style: TextStyle(
          color: color,
          fontSize: 12,
          fontWeight: FontWeight.w600,
        ),
      ),
    );
  }
}

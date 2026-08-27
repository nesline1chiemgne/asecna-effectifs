import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

/// Fond ASECNA - version corporate claire (plus de mesh gradient).
/// Conserve pour compat retro : rend juste un fond uni gris tres clair.
class MeshBackground extends StatelessWidget {
  final Widget? child;
  const MeshBackground({super.key, this.child});

  @override
  Widget build(BuildContext context) {
    return Container(
      color: AppTheme.asecnaBg,
      child: child,
    );
  }
}

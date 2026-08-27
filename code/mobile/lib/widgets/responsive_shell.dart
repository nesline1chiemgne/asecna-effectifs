import 'package:flutter/material.dart';
import 'asecna_drawer.dart';

/// Coque responsive :
///   - Grand ecran (>=900px, cas web/desktop) : sidebar permanent a gauche
///   - Mobile / tablette (<900px) : drawer classique togglable via hamburger
///     (le drawer est declare dans le Scaffold enfant, pas ici)
class ResponsiveShell extends StatelessWidget {
  final Widget child;
  final String currentRoute;
  const ResponsiveShell({
    super.key,
    required this.child,
    this.currentRoute = '',
  });

  static const double _breakpoint = 900;

  @override
  Widget build(BuildContext context) {
    final width = MediaQuery.of(context).size.width;
    final isWide = width >= _breakpoint;
    if (!isWide) return child;

    return Row(
      children: [
        SizedBox(
          width: 260,
          child: AsecnaDrawer(currentRoute: currentRoute),
        ),
        Expanded(child: child),
      ],
    );
  }
}

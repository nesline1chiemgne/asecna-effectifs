import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../services/auth_service.dart';
import '../theme/app_theme.dart';
import 'theme_toggle.dart';
import '../screens/chatbot_screen.dart';
import '../screens/competences_screen.dart';
import '../screens/conges_screen.dart';
import '../screens/coulissement_screen.dart';
import '../screens/dashboard_screen.dart';
import '../screens/missions_screen.dart';
import '../screens/notifications_screen.dart';
import '../screens/permissions_screen.dart';
import '../screens/profil_screen.dart';
import 'responsive_shell.dart';

/// Sidebar mobile ASECNA - style AdminLTE / corporate clair.
///   - fond blanc, bordure grise
///   - header avec logo ASECNA + intitule bleu
///   - items = icone gauche + label, item selectionne = fond bleu clair +
///     liseret bleu a gauche (pattern AdminLTE v3/v4)
class AsecnaDrawer extends StatelessWidget {
  final String currentRoute;

  const AsecnaDrawer({super.key, this.currentRoute = ''});

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthService>();
    final user = auth.user;

    return Drawer(
      backgroundColor: AppTheme.asecnaCard,
      width: 280,
      elevation: 1,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.zero),
      child: Column(
        children: [
          // ------- Header -------
          Container(
            padding: const EdgeInsets.fromLTRB(20, 40, 20, 20),
            decoration: const BoxDecoration(
              color: AppTheme.asecnaCard,
              border: Border(
                bottom: BorderSide(color: AppTheme.asecnaBorder),
              ),
            ),
            child: Row(
              children: [
                Container(
                  width: 44,
                  height: 44,
                  padding: const EdgeInsets.all(4),
                  decoration: BoxDecoration(
                    color: Colors.white,
                    borderRadius: BorderRadius.circular(6),
                    border: Border.all(color: AppTheme.asecnaBorder),
                  ),
                  child: Image.asset(
                    'assets/images/logo-asecna.png',
                    fit: BoxFit.contain,
                    errorBuilder: (_, __, ___) => const Icon(
                        Icons.flight_takeoff, color: AppTheme.asecnaPrimary),
                  ),
                ),
                const SizedBox(width: 12),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: const [
                    Text('ASECNA',
                        style: TextStyle(
                            color: AppTheme.asecnaPrimary,
                            fontSize: 15,
                            fontWeight: FontWeight.bold,
                            letterSpacing: 1.2)),
                    Text('EFFECTIFS',
                        style: TextStyle(
                            color: AppTheme.asecnaMuted,
                            fontSize: 11,
                            fontWeight: FontWeight.w600,
                            letterSpacing: 2)),
                  ],
                ),
              ],
            ),
          ),
          const SizedBox(height: 6),
          // ------- Items -------
          Expanded(
            child: ListView(
              padding: const EdgeInsets.symmetric(vertical: 4),
              children: [
                _item(context,
                    icon: Icons.dashboard_outlined,
                    label: 'Tableau de bord',
                    route: 'dashboard',
                    onTap: () => _replace(context, 'dashboard',
                        const DashboardScreen())),
                _item(context,
                    icon: Icons.person_outline,
                    label: 'Mon profil',
                    route: 'profil',
                    onTap: () => _replace(
                        context, 'profil', const ProfilScreen())),
                _item(context,
                    icon: Icons.beach_access_outlined,
                    label: 'Congés',
                    route: 'conges',
                    onTap: () => _replace(
                        context, 'conges', const CongesScreen())),
                _item(context,
                    icon: Icons.event_available_outlined,
                    label: 'Permissions',
                    route: 'permissions',
                    onTap: () => _replace(
                        context, 'permissions', const PermissionsScreen())),
                _item(context,
                    icon: Icons.swap_horiz_outlined,
                    label: 'Coulissement',
                    route: 'coulissement',
                    onTap: () => _replace(context, 'coulissement',
                        const CoulissementScreen())),
                _item(context,
                    icon: Icons.flight_outlined,
                    label: 'Missions',
                    route: 'missions',
                    onTap: () => _replace(
                        context, 'missions', const MissionsScreen())),
                _item(context,
                    icon: Icons.workspace_premium_outlined,
                    label: 'Compétences',
                    route: 'competences',
                    onTap: () => _replace(context, 'competences',
                        const CompetencesScreen())),
                _item(context,
                    icon: Icons.notifications_outlined,
                    label: 'Notifications',
                    route: 'notifications',
                    onTap: () => _replace(context, 'notifications',
                        const NotificationsScreen())),
                // Assistant Tour de Contrôle réservé au chef d'unité
                if (user?.estChefUnite == true)
                  _item(context,
                      icon: Icons.headset_mic_outlined,
                      label: 'Tour de Contrôle',
                      route: 'chatbot',
                      onTap: () => _replace(
                          context, 'chatbot', const ChatbotScreen())),
              ],
            ),
          ),
          // ------- Footer user -------
          Container(
            padding: const EdgeInsets.all(14),
            decoration: const BoxDecoration(
              color: Color(0xFFF8FAFC),
              border: Border(
                top: BorderSide(color: AppTheme.asecnaBorder),
              ),
            ),
            child: Row(
              children: [
                CircleAvatar(
                  radius: 18,
                  backgroundColor: AppTheme.asecnaPrimary,
                  child: Text(
                    _initials(user?.nomComplet ?? '?'),
                    style: const TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.bold,
                        fontSize: 13),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        user?.nomComplet ?? '',
                        style: const TextStyle(
                            color: AppTheme.asecnaText,
                            fontWeight: FontWeight.w600,
                            fontSize: 13),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                      Text(
                        user?.role ?? '',
                        style: const TextStyle(
                            color: AppTheme.asecnaMuted, fontSize: 11),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ],
                  ),
                ),
                const ThemeToggle(),
                IconButton(
                  tooltip: 'Déconnexion',
                  icon: const Icon(Icons.logout, color: AppTheme.asecnaMuted),
                  onPressed: () {
                    Navigator.of(context).pop();
                    context.read<AuthService>().logout();
                  },
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _item(BuildContext context,
      {required IconData icon,
      required String label,
      required String route,
      required VoidCallback onTap}) {
    final selected = currentRoute == route;
    return Material(
      color: selected ? AppTheme.asecnaBlueLight : Colors.transparent,
      child: InkWell(
        onTap: onTap,
        child: Container(
          decoration: BoxDecoration(
            border: Border(
              left: BorderSide(
                color: selected ? AppTheme.asecnaPrimary : Colors.transparent,
                width: 4,
              ),
            ),
          ),
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          child: Row(
            children: [
              Icon(icon,
                  color: selected ? AppTheme.asecnaPrimary : AppTheme.asecnaMuted,
                  size: 20),
              const SizedBox(width: 12),
              Text(
                label,
                style: TextStyle(
                  color: selected ? AppTheme.asecnaPrimary : AppTheme.asecnaText,
                  fontWeight: selected ? FontWeight.w600 : FontWeight.w500,
                  fontSize: 14,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  /// Remplace la route courante par [page] enveloppee dans [ResponsiveShell].
  void _replace(BuildContext context, String route, Widget page) {
    final scaffold = Scaffold.maybeOf(context);
    if (scaffold?.isDrawerOpen ?? false) Navigator.of(context).pop();
    Navigator.of(context).pushReplacement(
      MaterialPageRoute(
        builder: (_) => ResponsiveShell(currentRoute: route, child: page),
      ),
    );
  }

  String _initials(String name) {
    final parts = name.trim().split(RegExp(r'\s+'));
    if (parts.length >= 2) return '${parts[0][0]}${parts[1][0]}'.toUpperCase();
    if (parts.isNotEmpty && parts[0].isNotEmpty) return parts[0][0].toUpperCase();
    return '?';
  }
}

/// Fond soft ASECNA - devenu un simple fond clair uniforme (style corporate).
/// Conserve pour compat des ecrans qui l'utilisent encore.
class AsecnaBackground extends StatelessWidget {
  final Widget child;
  const AsecnaBackground({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    return Container(
      color: AppTheme.asecnaBg,
      child: child,
    );
  }
}

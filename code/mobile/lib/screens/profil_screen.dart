import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../services/auth_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';
import '../widgets/theme_toggle.dart';

/// Ecran profil agent - style corporate AdminLTE, aligne 1:1 avec
/// la ProfilPage du frontend web. Auto-recharge le profil si le user
/// est absent (cache invalide apres update AppUser).
class ProfilScreen extends StatefulWidget {
  const ProfilScreen({super.key});

  @override
  State<ProfilScreen> createState() => _ProfilScreenState();
}

class _ProfilScreenState extends State<ProfilScreen> {
  bool _reloading = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _ensureUser());
  }

  Future<void> _ensureUser() async {
    final auth = context.read<AuthService>();
    if (auth.user == null && auth.initialized) {
      setState(() => _reloading = true);
      await auth.reloadUser();
      if (mounted) setState(() => _reloading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthService>();
    final u = auth.user;

    return Scaffold(
      drawer: const AsecnaDrawer(currentRoute: 'profil'),
      backgroundColor: AppTheme.bgFor(context),
      appBar: AppBar(
        title: const Text('Mon profil'),
        actions: [
          IconButton(
            tooltip: 'Actualiser',
            icon: const Icon(Icons.refresh),
            onPressed: _ensureUser,
          ),
          const ThemeToggle(),
        ],
      ),
      body: u == null
          ? Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (_reloading)
                    const CircularProgressIndicator(
                        color: AppTheme.asecnaPrimary)
                  else ...[
                    Icon(Icons.person_off_outlined,
                        size: 48, color: AppTheme.mutedFor(context)),
                    const SizedBox(height: 12),
                    Text('Profil non chargé',
                        style: TextStyle(
                            color: AppTheme.mutedFor(context), fontSize: 14)),
                    const SizedBox(height: 12),
                    OutlinedButton.icon(
                      onPressed: _ensureUser,
                      icon: const Icon(Icons.refresh),
                      label: const Text('Recharger le profil'),
                    ),
                  ]
                ],
              ),
            )
          : RefreshIndicator(
              onRefresh: _ensureUser,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  _headerCard(context, u.nomComplet, u.roleDisplay, u.matricule),
                  const SizedBox(height: 16),

                  _sectionCard(
                    context,
                    title: 'Informations personnelles',
                    icon: Icons.person_outline,
                    rows: [
                      _InfoRow(Icons.badge_outlined, 'Nom complet',
                          u.nomComplet),
                      _InfoRow(Icons.email_outlined, 'Email',
                          u.email.isEmpty ? '—' : u.email),
                      _InfoRow(Icons.phone_outlined, 'Téléphone',
                          u.telephone ?? '—'),
                      _InfoRow(Icons.tag_outlined, 'Matricule',
                          u.matricule ?? '—'),
                    ],
                  ),
                  const SizedBox(height: 16),

                  _sectionCard(
                    context,
                    title: 'Affectation',
                    icon: Icons.apartment_outlined,
                    rows: [
                      _InfoRow(Icons.work_outline, 'Poste', u.poste ?? '—'),
                      _InfoRow(Icons.location_city_outlined, 'Unité',
                          u.uniteNom ?? '—'),
                      _InfoRow(
                        Icons.schedule_outlined,
                        'Régime de travail',
                        u.regimeTravail == 'QUART'
                            ? 'Service quart (48h / 55h)'
                            : u.regimeTravail == 'BUREAU'
                                ? 'Bureau (8h/j, Lundi-Vendredi)'
                                : '—',
                      ),
                      _InfoRow(Icons.event_available_outlined,
                          "Date d'embauche", _fmtDate(u.dateEmbauche)),
                    ],
                  ),
                  const SizedBox(height: 24),

                  OutlinedButton.icon(
                    icon: const Icon(Icons.logout,
                        color: AppTheme.statusDanger, size: 18),
                    label: const Text('Se déconnecter',
                        style: TextStyle(color: AppTheme.statusDanger)),
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 14),
                      side: const BorderSide(color: AppTheme.statusDanger),
                      shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(4)),
                    ),
                    onPressed: () async {
                      await auth.logout();
                      if (context.mounted) {
                        Navigator.of(context).pushNamedAndRemoveUntil(
                            '/', (_) => false);
                      }
                    },
                  ),
                  const SizedBox(height: 24),
                ],
              ),
            ),
    );
  }

  Widget _headerCard(BuildContext ctx, String nomComplet, String roleDisplay,
      String? matricule) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: AppTheme.cardFor(ctx),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: AppTheme.borderFor(ctx)),
      ),
      child: Row(
        children: [
          CircleAvatar(
            radius: 36,
            backgroundColor: AppTheme.asecnaPrimary,
            child: Text(_initials(nomComplet),
                style: const TextStyle(
                    color: Colors.white,
                    fontSize: 22,
                    fontWeight: FontWeight.bold)),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(nomComplet,
                    style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                        color: AppTheme.textFor(ctx))),
                const SizedBox(height: 4),
                Container(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                  decoration: BoxDecoration(
                    color: AppTheme.asecnaBlueLight,
                    borderRadius: BorderRadius.circular(3),
                  ),
                  child: Text(roleDisplay,
                      style: const TextStyle(
                          fontSize: 11,
                          fontWeight: FontWeight.w600,
                          color: AppTheme.asecnaPrimary)),
                ),
                if (matricule != null) ...[
                  const SizedBox(height: 6),
                  Text('Matricule : $matricule',
                      style: TextStyle(
                          fontSize: 12, color: AppTheme.mutedFor(ctx))),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _sectionCard(BuildContext ctx,
      {required String title,
      required IconData icon,
      required List<_InfoRow> rows}) {
    return Container(
      decoration: BoxDecoration(
        color: AppTheme.cardFor(ctx),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: AppTheme.borderFor(ctx)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 14, 16, 10),
            child: Row(
              children: [
                Icon(icon, size: 18, color: AppTheme.asecnaPrimary),
                const SizedBox(width: 8),
                Text(title.toUpperCase(),
                    style: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.bold,
                        color: AppTheme.asecnaPrimary,
                        letterSpacing: 0.8)),
              ],
            ),
          ),
          Divider(height: 1, color: AppTheme.borderFor(ctx)),
          for (int i = 0; i < rows.length; i++) ...[
            _renderRow(ctx, rows[i]),
            if (i < rows.length - 1)
              Divider(
                  height: 1,
                  color: AppTheme.borderFor(ctx),
                  indent: 16,
                  endIndent: 16),
          ],
        ],
      ),
    );
  }

  Widget _renderRow(BuildContext ctx, _InfoRow r) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      child: Row(
        children: [
          Icon(r.icon, size: 18, color: AppTheme.mutedFor(ctx)),
          const SizedBox(width: 12),
          SizedBox(
            width: 130,
            child: Text(r.label,
                style: TextStyle(
                    color: AppTheme.mutedFor(ctx), fontSize: 12.5)),
          ),
          Expanded(
            child: Text(r.value,
                textAlign: TextAlign.right,
                style: TextStyle(
                    color: AppTheme.textFor(ctx),
                    fontSize: 13,
                    fontWeight: FontWeight.w600)),
          ),
        ],
      ),
    );
  }

  String _initials(String name) {
    final parts = name.trim().split(RegExp(r'\s+'));
    if (parts.isEmpty || parts.first.isEmpty) return '?';
    final first = parts.first[0];
    final last = parts.length > 1 ? parts.last[0] : '';
    return (first + last).toUpperCase();
  }

  String _fmtDate(String? iso) {
    if (iso == null || iso.isEmpty) return '—';
    final d = DateTime.tryParse(iso);
    if (d == null) return iso;
    const mois = [
      'janvier','février','mars','avril','mai','juin',
      'juillet','août','septembre','octobre','novembre','décembre'
    ];
    return '${d.day} ${mois[d.month - 1]} ${d.year}';
  }
}

class _InfoRow {
  final IconData icon;
  final String label;
  final String value;
  const _InfoRow(this.icon, this.label, this.value);
}

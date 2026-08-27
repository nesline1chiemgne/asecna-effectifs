import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../models/notification.dart';
import '../services/notifications_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  bool _loading = true;
  String? _error;
  List<AppNotification> _notifications = const [];
  final _tabs = const [
    ('', 'Toutes'),
    ('unread', 'Non lues'),
    ('fav', 'Favoris'),
  ];
  String _selected = '';

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _load());
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final svc = context.read<NotificationsService>();
      final all = await svc.lister();
      List<AppNotification> filtered;
      switch (_selected) {
        case 'unread':
          filtered = all.where((n) => !n.lue).toList();
          break;
        case 'fav':
          filtered = all.where((n) => n.favorite).toList();
          break;
        default:
          filtered = all;
      }
      setState(() {
        _notifications = filtered;
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  Future<void> _marquerLue(AppNotification n) async {
    if (n.lue) return;
    try {
      await context.read<NotificationsService>().marquerLue(n.id);
      _load();
    } catch (_) {}
  }

  Future<void> _toggleFav(AppNotification n) async {
    try {
      await context.read<NotificationsService>().toggleFavori(n.id);
      _load();
    } catch (_) {}
  }

  Future<void> _marquerToutesLues() async {
    try {
      await context.read<NotificationsService>().marquerToutesLues();
      _load();
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: const AsecnaDrawer(currentRoute: 'notifications'),
      backgroundColor: AppTheme.asecnaNavy,
      appBar: AppBar(
        title: const Text('Notifications'),
        actions: [
          if (_notifications.any((n) => !n.lue))
            IconButton(
              tooltip: 'Tout marquer comme lu',
              icon: const Icon(Icons.done_all),
              onPressed: _marquerToutesLues,
            ),
        ],
      ),
      body: Column(
        children: [
          SizedBox(
            height: 46,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              itemCount: _tabs.length,
              separatorBuilder: (_, __) => const SizedBox(width: 8),
              itemBuilder: (_, i) {
                final (key, label) = _tabs[i];
                final selected = _selected == key;
                return ChoiceChip(
                  label: Text(label),
                  selected: selected,
                  onSelected: (_) {
                    setState(() => _selected = key);
                    _load();
                  },
                  selectedColor: AppTheme.asecnaBlueDark.withValues(alpha: 0.15),
                  labelStyle: TextStyle(
                    color: selected
                        ? AppTheme.asecnaBlueDark
                        : AppTheme.textSecondary,
                    fontWeight: FontWeight.w600,
                    fontSize: 12,
                  ),
                );
              },
            ),
          ),
          const Divider(height: 1),
          Expanded(child: _body()),
        ],
      ),
    );
  }

  Widget _body() {
    if (_loading) return const Center(child: CircularProgressIndicator());
    if (_error != null) {
      return Center(child: Text(_error!,
          style: const TextStyle(color: AppTheme.statusRed)));
    }
    if (_notifications.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.notifications_none,
                size: 56, color: AppTheme.textSecondary),
            SizedBox(height: 12),
            Text('Aucune notification',
                style: TextStyle(color: AppTheme.textSecondary)),
          ],
        ),
      );
    }
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.separated(
        padding: const EdgeInsets.all(12),
        itemCount: _notifications.length,
        separatorBuilder: (_, __) => const SizedBox(height: 6),
        itemBuilder: (_, i) => _tile(_notifications[i]),
      ),
    );
  }

  Widget _tile(AppNotification n) {
    final f = DateFormat('d MMM yyyy - HH:mm', 'fr_FR');
    final (icon, color) = _iconForType(n.iconKey);
    return InkWell(
      onTap: () => _marquerLue(n),
      borderRadius: BorderRadius.circular(14),
      child: Container(
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: n.lue ? AppTheme.asecnaSurface : AppTheme.asecnaBlue.withValues(alpha: 0.05),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(
            color: n.lue
                ? AppTheme.borderDark
                : AppTheme.asecnaBlue.withValues(alpha: 0.3),
          ),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: color.withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(10),
              ),
              child: Icon(icon, color: color, size: 20),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          n.titre,
                          style: TextStyle(
                            fontWeight:
                                n.lue ? FontWeight.w500 : FontWeight.bold,
                            fontSize: 14,
                            color: AppTheme.textPrimary,
                          ),
                        ),
                      ),
                      if (!n.lue)
                        Container(
                          width: 8,
                          height: 8,
                          margin: const EdgeInsets.only(left: 6),
                          decoration: const BoxDecoration(
                            color: AppTheme.asecnaBlue,
                            shape: BoxShape.circle,
                          ),
                        ),
                    ],
                  ),
                  if (n.contenu.isNotEmpty) ...[
                    const SizedBox(height: 4),
                    Text(
                      n.contenu,
                      style: const TextStyle(
                          fontSize: 12.5, color: AppTheme.textSecondary),
                      maxLines: 3,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ],
                  const SizedBox(height: 6),
                  Text(
                    f.format(n.dateEnvoi),
                    style: const TextStyle(
                        color: AppTheme.textSecondary, fontSize: 11),
                  ),
                ],
              ),
            ),
            IconButton(
              tooltip: 'Favori',
              icon: Icon(
                n.favorite ? Icons.star_rounded : Icons.star_border_rounded,
                color: n.favorite ? AppTheme.asecnaGold : AppTheme.textSecondary,
              ),
              onPressed: () => _toggleFav(n),
            ),
          ],
        ),
      ),
    );
  }

  (IconData, Color) _iconForType(String key) {
    switch (key) {
      case 'CONGE':
        return (Icons.beach_access_rounded, AppTheme.asecnaBlue);
      case 'MISSION':
        return (Icons.flight_rounded, AppTheme.statusGreen);
      case 'COULISSEMENT':
        return (Icons.swap_horiz_rounded, AppTheme.asecnaGold);
      case 'CERTIF':
        return (Icons.workspace_premium_rounded, AppTheme.statusPurple);
      case 'MALADIE':
        return (Icons.medical_services_outlined, AppTheme.statusRed);
      case 'ALERT':
        return (Icons.warning_amber_rounded, AppTheme.statusAmber);
      default:
        return (Icons.notifications_rounded, AppTheme.textSecondary);
    }
  }
}

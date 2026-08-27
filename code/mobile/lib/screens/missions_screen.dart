import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../models/mission.dart';
import '../services/auth_service.dart';
import '../services/missions_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';
import '../widgets/statut_badge.dart';

/// Liste des missions de l'agent avec filtres statut (dynamiques cote backend).
class MissionsScreen extends StatefulWidget {
  const MissionsScreen({super.key});

  @override
  State<MissionsScreen> createState() => _MissionsScreenState();
}

class _MissionsScreenState extends State<MissionsScreen> {
  final _tabs = const [
    ('', 'Toutes'),
    ('EN_ATTENTE', 'En attente'),
    ('VALIDEE', 'À venir'),
    ('EN_COURS', 'En cours'),
    ('TERMINEE', 'Terminées'),
  ];

  String _selected = '';
  bool _loading = true;
  List<Mission> _missions = const [];
  String? _error;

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
      final list = await context.read<MissionsService>().lister(
            employeeId: context.read<AuthService>().user?.employeeId,
            statut: _selected.isEmpty ? null : _selected,
          );
      list.sort((a, b) => b.dateDebut.compareTo(a.dateDebut));
      setState(() {
        _missions = list;
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: const AsecnaDrawer(currentRoute: 'missions'),
      backgroundColor: AppTheme.asecnaNavy,
      appBar: AppBar(title: const Text('Mes missions')),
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
                  selectedColor: AppTheme.primary.withValues(alpha: 0.15),
                  labelStyle: TextStyle(
                    color: selected ? AppTheme.primary : AppTheme.textSecondary,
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
      return Center(
          child: Text(_error!, style: const TextStyle(color: AppTheme.statusRed)));
    }
    if (_missions.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.flight_takeoff_outlined,
                size: 56, color: AppTheme.textSecondary),
            SizedBox(height: 12),
            Text('Aucune mission',
                style: TextStyle(color: AppTheme.textSecondary)),
          ],
        ),
      );
    }
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.separated(
        padding: const EdgeInsets.all(12),
        itemCount: _missions.length,
        separatorBuilder: (_, __) => const SizedBox(height: 8),
        itemBuilder: (_, i) => _tile(_missions[i]),
      ),
    );
  }

  Widget _tile(Mission m) {
    final f = DateFormat('d MMM yyyy', 'fr_FR');
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(m.motif,
                      style: const TextStyle(
                          fontWeight: FontWeight.bold, fontSize: 15)),
                ),
                StatutBadge(statut: m.statut, label: m.statutLabel),
              ],
            ),
            const SizedBox(height: 6),
            Row(
              children: [
                const Icon(Icons.place_outlined,
                    size: 14, color: AppTheme.textSecondary),
                const SizedBox(width: 4),
                Text(m.lieu,
                    style: const TextStyle(
                        color: AppTheme.textSecondary, fontSize: 13)),
              ],
            ),
            const SizedBox(height: 4),
            Row(
              children: [
                const Icon(Icons.date_range,
                    size: 14, color: AppTheme.textSecondary),
                const SizedBox(width: 4),
                Text('${f.format(m.dateDebut)} → ${f.format(m.dateFin)}',
                    style: const TextStyle(
                        color: AppTheme.textSecondary, fontSize: 13)),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

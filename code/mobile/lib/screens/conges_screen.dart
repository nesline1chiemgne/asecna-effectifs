import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../models/conge.dart';
import '../services/auth_service.dart';
import '../services/conges_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';
import '../widgets/statut_badge.dart';
import 'nouveau_conge_screen.dart';

/// Liste des conges de l'agent avec filtres alignes sur le frontend web :
///   Tous | En attente | Validés (à venir) | En cours | Terminés | Rejetés
///
/// Les statuts affiches sont ceux calcules dynamiquement par le backend
/// (LeaveRequestSerializer.to_representation) : un conge dont la date_fin
/// est passee apparaitra automatiquement dans "Terminés", meme si sa
/// colonne statut BDD est encore 'validee' ou 'en_cours'.
class CongesScreen extends StatefulWidget {
  const CongesScreen({super.key});

  @override
  State<CongesScreen> createState() => _CongesScreenState();
}

class _CongesScreenState extends State<CongesScreen> {
  final _tabs = const [
    ('', 'Tous'),
    ('EN_ATTENTE_CHEF', 'En attente'),
    ('VALIDEE', 'Validés (à venir)'),
    ('EN_CONGE', 'En cours'),
    ('TERMINEE', 'Terminés'),
    ('REJETEE', 'Rejetés'),
  ];

  String _selected = '';
  bool _loading = true;
  List<Conge> _conges = const [];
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
    final auth = context.read<AuthService>();
    final svc = context.read<CongesService>();
    try {
      final list = await svc.lister(
        employeeId: auth.user?.employeeId,
        statut: _selected.isEmpty ? null : _selected,
      );
      list.sort((a, b) => b.dateDebut.compareTo(a.dateDebut));
      setState(() {
        _conges = list;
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
      drawer: const AsecnaDrawer(currentRoute: 'conges'),
      backgroundColor: AppTheme.asecnaNavy,
      appBar: AppBar(title: const Text('Mes congés')),
      floatingActionButton: FloatingActionButton.extended(
        icon: const Icon(Icons.add),
        label: const Text('Nouvelle demande'),
        onPressed: () async {
          final ok = await Navigator.of(context).push(
              MaterialPageRoute(builder: (_) => const NouveauCongeScreen()));
          if (ok == true) _load();
        },
      ),
      body: AsecnaBackground(
        child: Column(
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
      ),
    );
  }

  Widget _body() {
    if (_loading) return const Center(child: CircularProgressIndicator());
    if (_error != null) {
      return _empty(Icons.error_outline, 'Erreur', _error!);
    }
    if (_conges.isEmpty) {
      return _empty(Icons.inbox_outlined, 'Aucun congé',
          'Aucun congé ne correspond à ce filtre.');
    }
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.separated(
        padding: const EdgeInsets.all(12),
        itemCount: _conges.length,
        separatorBuilder: (_, __) => const SizedBox(height: 8),
        itemBuilder: (_, i) => _tile(_conges[i]),
      ),
    );
  }

  Widget _tile(Conge c) {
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
                  child: Text(c.typeCongeLibelle,
                      style: const TextStyle(
                          fontWeight: FontWeight.bold, fontSize: 15)),
                ),
                StatutBadge(statut: c.statut, label: c.statutLabel),
              ],
            ),
            const SizedBox(height: 6),
            Row(
              children: [
                const Icon(Icons.date_range,
                    size: 14, color: AppTheme.textSecondary),
                const SizedBox(width: 4),
                Text('${f.format(c.dateDebut)} → ${f.format(c.dateFin)}',
                    style: const TextStyle(
                        color: AppTheme.textSecondary, fontSize: 13)),
                const SizedBox(width: 12),
                const Icon(Icons.access_time,
                    size: 14, color: AppTheme.textSecondary),
                const SizedBox(width: 4),
                Text('${c.nbJours.toStringAsFixed(0)}j',
                    style: const TextStyle(
                        color: AppTheme.textSecondary, fontSize: 13)),
              ],
            ),
            if (c.motif != null && c.motif!.isNotEmpty) ...[
              const SizedBox(height: 8),
              Text(c.motif!,
                  style: const TextStyle(
                      color: AppTheme.textSecondary, fontSize: 12)),
            ],
            if (c.estRejete && (c.motifRefus?.isNotEmpty ?? false)) ...[
              const SizedBox(height: 8),
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: AppTheme.statusRed.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(Icons.info_outline,
                        size: 14, color: AppTheme.statusRed),
                    const SizedBox(width: 6),
                    Expanded(
                      child: Text('Motif du refus : ${c.motifRefus}',
                          style: const TextStyle(
                              color: AppTheme.statusRed, fontSize: 12)),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _empty(IconData icon, String title, String msg) {
    return ListView(
      children: [
        SizedBox(height: MediaQuery.of(context).size.height * 0.2),
        Center(
          child: Column(
            children: [
              Icon(icon, size: 56, color: AppTheme.textSecondary),
              const SizedBox(height: 12),
              Text(title,
                  style: const TextStyle(
                      fontSize: 18, fontWeight: FontWeight.bold)),
              const SizedBox(height: 6),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 40),
                child: Text(msg,
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: AppTheme.textSecondary)),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

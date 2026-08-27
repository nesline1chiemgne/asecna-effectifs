import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../models/proposition_coulissement.dart';
import '../services/auth_service.dart';
import '../services/coulissement_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';
import '../widgets/statut_badge.dart';

/// Ecran de gestion des propositions de coulissement recues par l'agent.
/// Un coulissement = un decalage de conge propose par le systeme (ou par
/// le chef, assiste par l'IA) pour resoudre un conflit d'effectif.
/// L'agent peut ACCEPTER ou REFUSER la proposition.
class CoulissementScreen extends StatefulWidget {
  const CoulissementScreen({super.key});

  @override
  State<CoulissementScreen> createState() => _CoulissementScreenState();
}

class _CoulissementScreenState extends State<CoulissementScreen> {
  bool _loading = true;
  String? _error;
  List<PropositionCoulissement> _propositions = const [];
  final _tabs = const [
    ('EN_ATTENTE', 'À traiter'),
    ('ACCEPTEE', 'Acceptées'),
    ('REFUSEE', 'Refusées'),
    ('', 'Toutes'),
  ];
  String _selected = 'EN_ATTENTE';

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
      final svc = context.read<CoulissementService>();
      final auth = context.read<AuthService>();
      final list = await svc.listerPropositions(
        employeeId: auth.user?.employeeId,
        statut: _selected.isEmpty ? null : _selected,
      );
      list.sort((a, b) => b.dateCreation.compareTo(a.dateCreation));
      setState(() {
        _propositions = list;
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  Future<void> _accepter(PropositionCoulissement p) async {
    final confirm = await _confirmDialog(
      'Accepter la proposition ?',
      'Votre congé sera décalé aux nouvelles dates proposées.',
      confirmLabel: 'Accepter',
      confirmColor: AppTheme.statusGreen,
    );
    if (confirm != true) return;
    try {
      await context.read<CoulissementService>().accepter(p.id);
      if (!mounted) return;
      _showSnack('Proposition acceptée.', AppTheme.statusGreen);
      _load();
    } catch (e) {
      if (mounted) _showSnack('Erreur : $e', AppTheme.statusRed);
    }
  }

  Future<void> _refuser(PropositionCoulissement p) async {
    final motif = await _promptMotif();
    if (motif == null) return;
    try {
      await context.read<CoulissementService>().refuser(p.id, motif: motif);
      if (!mounted) return;
      _showSnack('Proposition refusée.', AppTheme.statusRed);
      _load();
    } catch (e) {
      if (mounted) _showSnack('Erreur : $e', AppTheme.statusRed);
    }
  }

  Future<bool?> _confirmDialog(String title, String msg,
      {required String confirmLabel, required Color confirmColor}) {
    return showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(title),
        content: Text(msg),
        actions: [
          TextButton(
              onPressed: () => Navigator.of(ctx).pop(false),
              child: const Text('Annuler')),
          ElevatedButton(
            onPressed: () => Navigator.of(ctx).pop(true),
            style:
                ElevatedButton.styleFrom(backgroundColor: confirmColor),
            child: Text(confirmLabel),
          ),
        ],
      ),
    );
  }

  Future<String?> _promptMotif() {
    final ctrl = TextEditingController();
    return showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Motif du refus'),
        content: TextField(
          controller: ctrl,
          minLines: 2,
          maxLines: 4,
          decoration: const InputDecoration(
            hintText: 'Ex : dates incompatibles avec évènement familial...',
          ),
        ),
        actions: [
          TextButton(
              onPressed: () => Navigator.of(ctx).pop(),
              child: const Text('Annuler')),
          ElevatedButton(
            onPressed: () => Navigator.of(ctx).pop(ctrl.text.trim()),
            style: ElevatedButton.styleFrom(backgroundColor: AppTheme.statusRed),
            child: const Text('Refuser'),
          ),
        ],
      ),
    );
  }

  void _showSnack(String msg, Color color) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: color),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: const AsecnaDrawer(currentRoute: 'coulissement'),
      backgroundColor: AppTheme.asecnaNavy,
      appBar: AppBar(title: const Text('Coulissement')),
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
                  selectedColor: AppTheme.asecnaGold.withValues(alpha: 0.20),
                  labelStyle: TextStyle(
                    color: selected ? AppTheme.asecnaGold : AppTheme.textSecondary,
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
    if (_propositions.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.swap_horiz_rounded, size: 56, color: AppTheme.textSecondary),
            SizedBox(height: 12),
            Text('Aucune proposition',
                style: TextStyle(color: AppTheme.textSecondary)),
          ],
        ),
      );
    }
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.separated(
        padding: const EdgeInsets.all(12),
        itemCount: _propositions.length,
        separatorBuilder: (_, __) => const SizedBox(height: 8),
        itemBuilder: (_, i) => _tile(_propositions[i]),
      ),
    );
  }

  Widget _tile(PropositionCoulissement p) {
    final f = DateFormat('d MMM yyyy', 'fr_FR');
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.swap_horiz_rounded,
                    color: AppTheme.asecnaGold, size: 20),
                const SizedBox(width: 6),
                const Expanded(
                  child: Text('Proposition de coulissement',
                      style: TextStyle(
                          fontWeight: FontWeight.bold, fontSize: 14)),
                ),
                StatutBadge(statut: p.statut, label: p.statutLabel),
              ],
            ),
            const SizedBox(height: 12),
            _row('Dates initiales',
                '${f.format(p.dateDebutInitiale)} → ${f.format(p.dateFinInitiale)}',
                strike: true),
            _row('Nouvelles dates',
                '${f.format(p.dateDebutProposee)} → ${f.format(p.dateFinProposee)}',
                highlight: true),
            if (p.motif.isNotEmpty) ...[
              const SizedBox(height: 8),
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: AppTheme.asecnaGold.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(Icons.auto_awesome,
                        size: 14, color: AppTheme.asecnaGold),
                    const SizedBox(width: 6),
                    Expanded(
                        child: Text(p.motif,
                            style: const TextStyle(
                                fontSize: 12, color: AppTheme.textPrimary))),
                  ],
                ),
              ),
            ],
            if (p.estEnAttente) ...[
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () => _refuser(p),
                      icon: const Icon(Icons.close, color: AppTheme.statusRed),
                      label: const Text('Refuser',
                          style: TextStyle(color: AppTheme.statusRed)),
                      style: OutlinedButton.styleFrom(
                        side: const BorderSide(color: AppTheme.statusRed),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: () => _accepter(p),
                      icon: const Icon(Icons.check, size: 18),
                      label: const Text('Accepter'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppTheme.statusGreen,
                      ),
                    ),
                  ),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _row(String label, String value,
      {bool strike = false, bool highlight = false}) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(
        children: [
          SizedBox(
            width: 110,
            child: Text(label,
                style: const TextStyle(
                    color: AppTheme.textSecondary, fontSize: 12)),
          ),
          Expanded(
            child: Text(value,
                style: TextStyle(
                  fontSize: 13,
                  fontWeight: highlight ? FontWeight.w700 : FontWeight.w500,
                  color: highlight
                      ? AppTheme.asecnaBlueDark
                      : AppTheme.textPrimary,
                  decoration:
                      strike ? TextDecoration.lineThrough : TextDecoration.none,
                )),
          ),
        ],
      ),
    );
  }
}

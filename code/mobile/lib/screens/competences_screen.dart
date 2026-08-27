import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../models/competence.dart';
import '../services/auth_service.dart';
import '../services/competences_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';

/// Ecran de consultation des competences / certifications de l'agent.
/// Aligne sur la logique frontend web : vue "toutes" + vue "expirent bientot"
/// avec code couleur selon l'echeance.
class CompetencesScreen extends StatefulWidget {
  const CompetencesScreen({super.key});

  @override
  State<CompetencesScreen> createState() => _CompetencesScreenState();
}

class _CompetencesScreenState extends State<CompetencesScreen> {
  bool _loading = true;
  String? _error;
  List<Competence> _competences = const [];
  bool _showExpirantes = false;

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
      final svc = context.read<CompetencesService>();
      final auth = context.read<AuthService>();
      final list = _showExpirantes
          ? await svc.expirantes(employeeId: auth.user?.employeeId)
          : await svc.lister(employeeId: auth.user?.employeeId);
      list.sort((a, b) {
        final da = a.dateExpiration ?? DateTime(9999);
        final db = b.dateExpiration ?? DateTime(9999);
        return da.compareTo(db);
      });
      setState(() {
        _competences = list;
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
    final expiring = _competences.where((c) {
      final j = c.joursAvantExpiration;
      return j != null && j >= 0 && j <= 90;
    }).length;

    return Scaffold(
      drawer: const AsecnaDrawer(currentRoute: 'competences'),
      backgroundColor: AppTheme.asecnaNavy,
      appBar: AppBar(title: const Text('Mes compétences')),
      body: Column(
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            color: AppTheme.asecnaSurface,
            child: Row(
              children: [
                Expanded(
                  child: ChoiceChip(
                    label: Text(
                        'Toutes (${_showExpirantes ? '' : _competences.length})'),
                    selected: !_showExpirantes,
                    onSelected: (_) {
                      setState(() => _showExpirantes = false);
                      _load();
                    },
                    selectedColor: AppTheme.asecnaBlueDark.withValues(alpha: 0.15),
                    labelStyle: TextStyle(
                        color: !_showExpirantes
                            ? AppTheme.asecnaBlueDark
                            : AppTheme.textSecondary,
                        fontWeight: FontWeight.w600,
                        fontSize: 12),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: ChoiceChip(
                    label:
                        Text('Expirent bientôt${_showExpirantes ? "" : " ($expiring)"}'),
                    selected: _showExpirantes,
                    onSelected: (_) {
                      setState(() => _showExpirantes = true);
                      _load();
                    },
                    selectedColor: AppTheme.statusAmber.withValues(alpha: 0.15),
                    labelStyle: TextStyle(
                        color: _showExpirantes
                            ? AppTheme.statusAmber
                            : AppTheme.textSecondary,
                        fontWeight: FontWeight.w600,
                        fontSize: 12),
                  ),
                ),
              ],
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
    if (_competences.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.school_outlined, size: 56, color: AppTheme.textSecondary),
            SizedBox(height: 12),
            Text('Aucune compétence',
                style: TextStyle(color: AppTheme.textSecondary)),
          ],
        ),
      );
    }
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.separated(
        padding: const EdgeInsets.all(12),
        itemCount: _competences.length,
        separatorBuilder: (_, __) => const SizedBox(height: 8),
        itemBuilder: (_, i) => _tile(_competences[i]),
      ),
    );
  }

  Widget _tile(Competence c) {
    final f = DateFormat('d MMM yyyy', 'fr_FR');
    final level = c.niveauAlerte;
    final color = _colorForLevel(level);
    final labelAlerte = _labelForLevel(level, c.joursAvantExpiration);

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: color.withValues(alpha: 0.12),
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: Icon(Icons.workspace_premium_rounded,
                      color: color, size: 20),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(c.skillLibelle.isEmpty ? c.skillCode : c.skillLibelle,
                          style: const TextStyle(
                              fontWeight: FontWeight.bold, fontSize: 15)),
                      if (c.niveau != null)
                        Text('Niveau : ${c.niveau}',
                            style: const TextStyle(
                                fontSize: 12, color: AppTheme.textSecondary)),
                    ],
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(
                      horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: color.withValues(alpha: 0.15),
                    borderRadius: BorderRadius.circular(999),
                  ),
                  child: Text(labelAlerte,
                      style: TextStyle(
                          color: color,
                          fontWeight: FontWeight.w700,
                          fontSize: 11)),
                ),
              ],
            ),
            const SizedBox(height: 10),
            Row(
              children: [
                const Icon(Icons.event, size: 14, color: AppTheme.textSecondary),
                const SizedBox(width: 4),
                Text('Obtenue : ${f.format(c.dateObtention)}',
                    style: const TextStyle(
                        fontSize: 12, color: AppTheme.textSecondary)),
              ],
            ),
            if (c.dateExpiration != null) ...[
              const SizedBox(height: 2),
              Row(
                children: [
                  const Icon(Icons.hourglass_bottom,
                      size: 14, color: AppTheme.textSecondary),
                  const SizedBox(width: 4),
                  Text('Expire : ${f.format(c.dateExpiration!)}',
                      style: const TextStyle(
                          fontSize: 12, color: AppTheme.textSecondary)),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }

  Color _colorForLevel(String level) {
    switch (level) {
      case 'EXPIREE':
        return AppTheme.statusRed;
      case 'CRITIQUE':
        return AppTheme.statusRed;
      case 'URGENT':
        return AppTheme.statusAmber;
      case 'BIENTOT':
        return AppTheme.asecnaGold;
      case 'OK':
        return AppTheme.statusGreen;
      default:
        return AppTheme.statusGray;
    }
  }

  String _labelForLevel(String level, int? jours) {
    switch (level) {
      case 'EXPIREE':
        return 'Expirée';
      case 'CRITIQUE':
        return 'J-${jours ?? 0}';
      case 'URGENT':
        return 'J-${jours ?? 0}';
      case 'BIENTOT':
        return '${jours ?? 0} j';
      case 'OK':
        return 'À jour';
      default:
        return 'Permanente';
    }
  }
}

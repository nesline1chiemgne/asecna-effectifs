import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../services/api_client.dart';
import '../services/auth_service.dart';
import '../services/permissions_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';
import 'nouvelle_permission_screen.dart';

/// Liste des demandes de permission exceptionnelle de l'agent.
///
/// Permet d'en soumettre une nouvelle et d'en annuler tant qu'elles
/// sont "en_attente".
class PermissionsScreen extends StatefulWidget {
  const PermissionsScreen({super.key});

  @override
  State<PermissionsScreen> createState() => _PermissionsScreenState();
}

class _PermissionsScreenState extends State<PermissionsScreen> {
  bool _loading = true;
  String? _error;
  List<Map<String, dynamic>> _permissions = const [];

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
      final auth = context.read<AuthService>();
      final svc = context.read<PermissionsService>();
      final empId = auth.user?.employeeId;
      final list = await svc.lister(employeeId: empId);
      setState(() {
        _permissions = list;
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _error = e is ApiException ? e.message : e.toString();
        _loading = false;
      });
    }
  }

  Future<void> _annuler(int id) async {
    try {
      await context.read<PermissionsService>().annuler(id);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Demande annulée.')),
      );
      _load();
    } catch (e) {
      if (!mounted) return;
      final msg = e is ApiException ? e.message : e.toString();
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Annulation impossible : $msg')),
      );
    }
  }

  Color _colorFor(String statut) {
    switch (statut) {
      case 'validee':
        return AppTheme.statusGreen;
      case 'refusee':
        return AppTheme.statusRed;
      case 'annulee':
        return AppTheme.textSecondary;
      case 'en_attente':
      default:
        return AppTheme.statusAmber;
    }
  }

  IconData _iconFor(String categorie) {
    return categorie == 'MALHEUREUX'
        ? Icons.sentiment_very_dissatisfied
        : Icons.celebration;
  }

  @override
  Widget build(BuildContext context) {
    final f = DateFormat('d MMM yyyy', 'fr_FR');
    return Scaffold(
      appBar: AppBar(title: const Text('Mes permissions')),
      drawer: const AsecnaDrawer(currentRoute: 'permissions'),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () async {
          final ok = await Navigator.of(context).push<bool>(
            MaterialPageRoute(
                builder: (_) => const NouvellePermissionScreen()),
          );
          if (ok == true) _load();
        },
        icon: const Icon(Icons.add),
        label: const Text('Nouvelle demande'),
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text(_error!,
                        textAlign: TextAlign.center,
                        style: const TextStyle(color: AppTheme.statusRed)),
                  ),
                )
              : _permissions.isEmpty
                  ? const Center(
                      child: Text(
                        'Aucune demande de permission pour le moment.',
                        style: TextStyle(color: AppTheme.textSecondary),
                      ),
                    )
                  : RefreshIndicator(
                      onRefresh: _load,
                      child: ListView.separated(
                        padding: const EdgeInsets.all(16),
                        itemCount: _permissions.length,
                        separatorBuilder: (_, __) => const SizedBox(height: 12),
                        itemBuilder: (context, i) {
                          final p = _permissions[i];
                          final statut = (p['statut'] ?? '').toString();
                          final cat = (p['categorie'] ?? '').toString();
                          final libelle = (p['permission_type_libelle'] ??
                                  p['permission_type']?.toString() ??
                                  'Permission')
                              .toString();
                          final debut = DateTime.tryParse(
                              (p['date_debut'] ?? '').toString());
                          final fin = DateTime.tryParse(
                              (p['date_fin'] ?? '').toString());
                          final jours = p['jours_decomptes']?.toString() ?? '-';
                          final color = _colorFor(statut);
                          return Card(
                            child: ListTile(
                              leading: CircleAvatar(
                                backgroundColor:
                                    color.withValues(alpha: 0.15),
                                child: Icon(_iconFor(cat), color: color),
                              ),
                              title: Text(libelle,
                                  style: const TextStyle(
                                      fontWeight: FontWeight.w600)),
                              subtitle: Text(
                                '${debut != null ? f.format(debut) : "?"}'
                                ' → '
                                '${fin != null ? f.format(fin) : "?"}'
                                ' · $jours j',
                              ),
                              trailing: Column(
                                mainAxisAlignment: MainAxisAlignment.center,
                                crossAxisAlignment: CrossAxisAlignment.end,
                                children: [
                                  Container(
                                    padding: const EdgeInsets.symmetric(
                                        horizontal: 8, vertical: 3),
                                    decoration: BoxDecoration(
                                      color: color.withValues(alpha: 0.15),
                                      borderRadius: BorderRadius.circular(6),
                                    ),
                                    child: Text(
                                      (p['statut_display'] ?? statut)
                                          .toString(),
                                      style: TextStyle(
                                          color: color,
                                          fontSize: 11,
                                          fontWeight: FontWeight.w600),
                                    ),
                                  ),
                                  if (statut == 'en_attente') ...[
                                    const SizedBox(height: 6),
                                    InkWell(
                                      onTap: () =>
                                          _annuler((p['id'] as num).toInt()),
                                      child: const Text('Annuler',
                                          style: TextStyle(
                                              fontSize: 11,
                                              color: AppTheme.statusRed,
                                              decoration:
                                                  TextDecoration.underline)),
                                    ),
                                  ]
                                ],
                              ),
                            ),
                          );
                        },
                      ),
                    ),
    );
  }
}

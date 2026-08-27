import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../services/api_client.dart';
import '../services/auth_service.dart';
import '../services/permissions_service.dart';
import '../theme/app_theme.dart';

/// Formulaire de demande de permission exceptionnelle - VERSION SIMPLIFIEE.
///
/// L'agent decrit LIBREMENT la raison de sa permission (mariage, naissance,
/// maternite, deces, maladie, autre...) et donne la date de l'evenement.
/// Le chef d'unite lit le motif, decide de la validite et attribue le
/// NOMBRE DE JOURS effectivement accordes lors de la validation.
///
/// Cote agent : plus de dropdown de types. Un seul type generique
/// (PERM_GENERIQUE) est envoye au backend, avec le motif en texte libre.
class NouvellePermissionScreen extends StatefulWidget {
  const NouvellePermissionScreen({super.key});

  @override
  State<NouvellePermissionScreen> createState() =>
      _NouvellePermissionScreenState();
}

class _NouvellePermissionScreenState extends State<NouvellePermissionScreen> {
  bool _loadingTypes = true;
  bool _submitting = false;
  String? _error;

  Map<String, dynamic>? _permGenerique;
  DateTime? _dateEvenement;
  final _motifCtrl = TextEditingController();
  final _justificatifCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _loadType());
  }

  @override
  void dispose() {
    _motifCtrl.dispose();
    _justificatifCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadType() async {
    try {
      final types = await context.read<PermissionsService>().types();
      // Recuperer le type generique par defaut ; fallback : premier type dispo
      Map<String, dynamic>? found;
      for (final t in types) {
        if ((t['code']?.toString() ?? '').toUpperCase() == 'PERM_GENERIQUE') {
          found = t; break;
        }
      }
      found ??= types.isNotEmpty ? types.first : null;
      setState(() {
        _permGenerique = found;
        _loadingTypes = false;
      });
    } catch (e) {
      setState(() {
        _error = e is ApiException
            ? 'Impossible de charger le type de permission : ${e.message}'
            : e.toString();
        _loadingTypes = false;
      });
    }
  }

  Future<void> _submit() async {
    if (_permGenerique == null) {
      setState(() => _error =
          'Type de permission non disponible. Contactez l\'administrateur.');
      return;
    }
    if (_dateEvenement == null) {
      setState(() => _error = "Renseignez la date de l'événement.");
      return;
    }
    if (_motifCtrl.text.trim().length < 5) {
      setState(() => _error =
          'Décrivez le motif de votre permission (au moins 5 caractères).');
      return;
    }

    final auth = context.read<AuthService>();
    final svc = context.read<PermissionsService>();
    final empId = auth.user?.employeeId;
    if (empId == null) {
      setState(() => _error = 'Session invalide');
      return;
    }

    setState(() {
      _submitting = true;
      _error = null;
    });

    // Envoi minimal : le chef fixera la duree reelle a la validation.
    // On envoie date_debut = date_fin = date_evenement, 1 jour, jusqu'a la
    // decision du chef.
    try {
      await svc.creer(
        employeeId: empId,
        permissionTypeId: (_permGenerique!['id'] as num).toInt(),
        dateEvenement: _dateEvenement!,
        dateDebut: _dateEvenement!,
        dateFin: _dateEvenement!,
        joursDecomptes: 1,
        motif: _motifCtrl.text.trim(),
        justificatifUrl: _justificatifCtrl.text.trim().isEmpty
            ? null
            : _justificatifCtrl.text.trim(),
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
              "Demande envoyée. Le chef d'unité attribuera le nombre de jours."),
          backgroundColor: AppTheme.statusGreen,
        ),
      );
      Navigator.of(context).pop(true);
    } catch (e) {
      setState(() {
        _error = e is ApiException ? e.message : e.toString();
        _submitting = false;
      });
    }
  }

  Future<void> _pickDate() async {
    final now = DateTime.now();
    final picked = await showDatePicker(
      context: context,
      initialDate: _dateEvenement ?? now,
      firstDate: now.subtract(const Duration(days: 90)),
      lastDate: DateTime(now.year + 2),
      locale: const Locale('fr', 'FR'),
    );
    if (picked == null) return;
    setState(() => _dateEvenement = picked);
  }

  @override
  Widget build(BuildContext context) {
    final f = DateFormat('d MMM yyyy', 'fr_FR');
    return Scaffold(
      appBar: AppBar(title: const Text('Nouvelle demande de permission')),
      body: _loadingTypes
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                // Bandeau info
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: AppTheme.asecnaPrimary.withValues(alpha: 0.08),
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(
                        color:
                            AppTheme.asecnaPrimary.withValues(alpha: 0.3)),
                  ),
                  child: const Row(
                    children: [
                      Icon(Icons.info_outline,
                          size: 20, color: AppTheme.asecnaPrimary),
                      SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          "Décrivez librement votre motif (mariage, naissance, "
                          "maternité, décès, maladie...). Le chef d'unité "
                          "attribuera le nombre de jours accordés.",
                          style: TextStyle(
                              fontSize: 12, color: AppTheme.asecnaPrimary),
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),

                // Date de l'evenement
                const Text("Date de l'événement",
                    style: TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 6),
                _dateField(
                  _dateEvenement == null ? null : f.format(_dateEvenement!),
                  _pickDate,
                ),

                const SizedBox(height: 16),

                // Motif (obligatoire, texte libre)
                const Text("Motif de la permission *",
                    style: TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 6),
                TextField(
                  controller: _motifCtrl,
                  minLines: 3,
                  maxLines: 5,
                  decoration: const InputDecoration(
                    hintText:
                        "Ex. : mariage religieux le 15 septembre, naissance "
                        "de mon enfant, décès de ma mère...",
                  ),
                ),
                const SizedBox(height: 6),
                const Text(
                  "Soyez précis : le chef décidera du nombre de jours accordés "
                  "en fonction de la nature exacte de l'événement.",
                  style: TextStyle(
                      fontSize: 11,
                      fontStyle: FontStyle.italic,
                      color: AppTheme.textSecondary),
                ),

                const SizedBox(height: 16),

                // Justificatif (facultatif)
                const Text("Justificatif (facultatif)",
                    style: TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 6),
                TextField(
                  controller: _justificatifCtrl,
                  decoration: const InputDecoration(
                    hintText: "URL / référence du document scanné",
                  ),
                ),
                const SizedBox(height: 6),
                const Text(
                  "Le justificatif physique original devra être remis au chef "
                  "d'unité à votre retour.",
                  style: TextStyle(
                      fontSize: 11,
                      fontStyle: FontStyle.italic,
                      color: AppTheme.textSecondary),
                ),

                if (_error != null) ...[
                  const SizedBox(height: 12),
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: AppTheme.statusRed.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Row(
                      children: [
                        const Icon(Icons.error_outline,
                            color: AppTheme.statusRed, size: 18),
                        const SizedBox(width: 8),
                        Expanded(
                          child: Text(_error!,
                              style: const TextStyle(
                                  color: AppTheme.statusRed, fontSize: 13)),
                        ),
                      ],
                    ),
                  ),
                ],

                const SizedBox(height: 24),
                ElevatedButton(
                  onPressed: _submitting ? null : _submit,
                  child: _submitting
                      ? const SizedBox(
                          height: 20,
                          width: 20,
                          child: CircularProgressIndicator(
                              color: Colors.white, strokeWidth: 2),
                        )
                      : const Text('Envoyer la demande'),
                ),
              ],
            ),
    );
  }

  Widget _dateField(String? value, VoidCallback onTap) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: InputDecorator(
        decoration: const InputDecoration(
          suffixIcon: Icon(Icons.calendar_today, size: 18),
        ),
        child: Text(value ?? 'JJ/MM/AAAA',
            style: TextStyle(
                color: value == null
                    ? AppTheme.textSecondary
                    : AppTheme.textPrimary)),
      ),
    );
  }
}

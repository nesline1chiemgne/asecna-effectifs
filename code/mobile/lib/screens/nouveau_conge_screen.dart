import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../services/api_client.dart';
import '../services/auth_service.dart';
import '../services/conges_service.dart';
import '../theme/app_theme.dart';

/// Formulaire de demande de conge.
///
/// Applique la regle metier ASECNA cote client (defense en profondeur) :
///   - Conge annuel (code 'ANN') : 30 jours strict, un seul par an.
/// La validation stricte reste faite cote backend, on n'affiche ici que
/// des messages d'aide.
class NouveauCongeScreen extends StatefulWidget {
  const NouveauCongeScreen({super.key});

  @override
  State<NouveauCongeScreen> createState() => _NouveauCongeScreenState();
}

class _NouveauCongeScreenState extends State<NouveauCongeScreen> {
  bool _loadingTypes = true;
  bool _submitting = false;
  String? _error;

  List<Map<String, dynamic>> _types = const [];
  Map<String, dynamic>? _selectedType;
  DateTime? _dateDebut;
  DateTime? _dateFin;
  final _motifCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _loadTypes());
  }

  @override
  void dispose() {
    _motifCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadTypes() async {
    try {
      final t = await context.read<CongesService>().types();
      setState(() {
        _types = t;
        _loadingTypes = false;
      });
    } catch (e) {
      setState(() {
        _error = e is ApiException
            ? 'Impossible de charger les types de congé : ${e.message}'
            : e.toString();
        _loadingTypes = false;
      });
    }
  }

  bool get _isAnnuel => (_selectedType?['code'] ?? '') == 'ANN';

  /// Compte les jours ouvres (lundi-vendredi) entre date_debut et date_fin,
  /// inclusifs, conformement au Code du travail camerounais.
  int? get _dureeJoursOuvres {
    if (_dateDebut == null || _dateFin == null) return null;
    if (_dateFin!.isBefore(_dateDebut!)) return 0;
    int count = 0;
    var d = _dateDebut!;
    while (!d.isAfter(_dateFin!)) {
      // DateTime.weekday : 1=lundi ... 7=dimanche. Ouvre = 1..5.
      if (d.weekday >= DateTime.monday && d.weekday <= DateTime.friday) {
        count++;
      }
      d = d.add(const Duration(days: 1));
    }
    return count;
  }

  int? get _dureeJoursCalendaires {
    if (_dateDebut == null || _dateFin == null) return null;
    return _dateFin!.difference(_dateDebut!).inDays + 1;
  }

  /// Ajoute [n] jours ouvres a [start] et retourne la date correspondant
  /// au n-ieme jour ouvre (inclusif). Ex : 30 jours ouvres a partir d'un lundi.
  static DateTime _addBusinessDays(DateTime start, int n) {
    if (n <= 0) return start;
    var d = start;
    int count = 0;
    // On demarre : si start est deja un jour ouvre on compte 1
    while (true) {
      if (d.weekday >= DateTime.monday && d.weekday <= DateTime.friday) {
        count++;
        if (count == n) return d;
      }
      d = d.add(const Duration(days: 1));
    }
  }

  String? _validateBusinessRule() {
    if (_isAnnuel && _dureeJoursOuvres != null && _dureeJoursOuvres != 30) {
      return "Congé annuel ASECNA : 30 jours ouvrés obligatoires (du lundi au vendredi). "
          "Vous avez saisi $_dureeJoursOuvres jour(s) ouvré(s).";
    }
    if (_dateDebut != null &&
        _dateFin != null &&
        _dateFin!.isBefore(_dateDebut!)) {
      return 'Date de fin antérieure à la date de début';
    }
    // Refuser un debut sur un weekend
    if (_dateDebut != null &&
        (_dateDebut!.weekday == DateTime.saturday ||
         _dateDebut!.weekday == DateTime.sunday)) {
      return "La date de début doit être un jour ouvré (lundi - vendredi).";
    }
    return null;
  }

  Future<void> _submit() async {
    final ruleError = _validateBusinessRule();
    if (ruleError != null) {
      setState(() => _error = ruleError);
      return;
    }
    if (_selectedType == null || _dateDebut == null || _dateFin == null) {
      setState(() => _error = 'Type de congé et dates requis');
      return;
    }

    final auth = context.read<AuthService>();
    final svc = context.read<CongesService>();
    final empId = auth.user?.employeeId;
    if (empId == null) {
      setState(() => _error = 'Session invalide');
      return;
    }

    setState(() {
      _submitting = true;
      _error = null;
    });

    try {
      await svc.creer(
        employeeId: empId,
        leaveTypeId: (_selectedType!['id'] as num).toInt(),
        dateDebut: _dateDebut!,
        dateFin: _dateFin!,
        motif: _motifCtrl.text.trim().isEmpty ? null : _motifCtrl.text.trim(),
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Demande envoyée. En attente de validation du chef.'),
          backgroundColor: AppTheme.statusGreen,
        ),
      );
      Navigator.of(context).pop(true);
    } catch (e) {
      setState(() {
        // On extrait le message backend brut si dispo (message DRF
        // deja mis en forme dans ApiClient) plutot que "ApiException(400): ...".
        _error = e is ApiException ? e.message : e.toString();
        _submitting = false;
      });
    }
  }

  Future<void> _pickDate(bool debut) async {
    final now = DateTime.now();
    final initial = debut ? (_dateDebut ?? now) : (_dateFin ?? (_dateDebut ?? now));
    final picked = await showDatePicker(
      context: context,
      initialDate: initial,
      firstDate: now.subtract(const Duration(days: 30)),
      lastDate: DateTime(now.year + 2),
      locale: const Locale('fr', 'FR'),
    );
    if (picked == null) return;
    setState(() {
      if (debut) {
        _dateDebut = picked;
        // Auto-remplir la date de fin = 30 jours ouvres a partir de la date
        // de debut (Code du travail camerounais : weekends non decomptes).
        _dateFin = _addBusinessDays(picked, 30);
      } else {
        _dateFin = picked;
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final f = DateFormat('d MMM yyyy', 'fr_FR');
    return Scaffold(
      appBar: AppBar(title: const Text('Nouvelle demande de congé')),
      body: _loadingTypes
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                const Text('Type de congé',
                    style: TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 6),
                DropdownButtonFormField<Map<String, dynamic>>(
                  value: _selectedType,
                  hint: const Text('Sélectionner...'),
                  items: _types
                      .map((t) => DropdownMenuItem(
                            value: t,
                            child: Text(t['libelle']?.toString() ??
                                t['code']?.toString() ??
                                ''),
                          ))
                      .toList(),
                  onChanged: (v) => setState(() => _selectedType = v),
                ),
                if (_isAnnuel) ...[
                  const SizedBox(height: 8),
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: AppTheme.statusAmber.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: const Row(
                      children: [
                        Icon(Icons.info_outline,
                            size: 16, color: AppTheme.statusAmber),
                        SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            "Congé annuel : 30 jours ouvrés obligatoires (lundi - vendredi, "
                            "weekends non décomptés — Code du travail camerounais).",
                            style: TextStyle(
                                fontSize: 12, color: AppTheme.statusAmber),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
                const SizedBox(height: 16),
                Row(
                  children: [
                    Expanded(
                      child: _dateField('Date de début',
                          _dateDebut == null ? null : f.format(_dateDebut!),
                          () => _pickDate(true)),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _dateField('Date de fin',
                          _dateFin == null ? null : f.format(_dateFin!),
                          () => _pickDate(false)),
                    ),
                  ],
                ),
                if (_dureeJoursOuvres != null) ...[
                  const SizedBox(height: 8),
                  Text(
                    'Durée : $_dureeJoursOuvres jour(s) ouvré(s) '
                    '(${_dureeJoursCalendaires} j calendaires, weekends exclus)',
                    style: const TextStyle(
                        color: AppTheme.textSecondary, fontSize: 13),
                  ),
                ],
                const SizedBox(height: 16),
                TextField(
                  controller: _motifCtrl,
                  minLines: 3,
                  maxLines: 5,
                  decoration: const InputDecoration(
                    labelText: 'Motif (facultatif)',
                    hintText: 'Précisez si nécessaire...',
                  ),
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

  Widget _dateField(String label, String? value, VoidCallback onTap) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: InputDecorator(
        decoration: InputDecoration(
          labelText: label,
          suffixIcon: const Icon(Icons.calendar_today, size: 18),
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

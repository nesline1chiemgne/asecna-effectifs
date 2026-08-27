import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_scaffold.dart';

/// Inscription en suppleance du chef d'unite (aligne sur RegisterPage.tsx).
/// Le compte est cree INACTIF cote Django : la hierarchie ASECNA doit
/// l'activer via l'admin avant que l'agent puisse se connecter.
class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _username = TextEditingController();
  final _email = TextEditingController();
  final _prenom = TextEditingController();
  final _nom = TextEditingController();
  final _matricule = TextEditingController();
  final _telephone = TextEditingController();
  final _password = TextEditingController();
  final _passwordConfirm = TextEditingController();
  final _motif = TextEditingController();
  final _formKey = GlobalKey<FormState>();

  bool _showPwd = false;
  bool _loading = false;
  String? _error;
  bool _success = false;

  @override
  void dispose() {
    for (final c in [
      _username,
      _email,
      _prenom,
      _nom,
      _matricule,
      _telephone,
      _password,
      _passwordConfirm,
      _motif,
    ]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    if (_password.text != _passwordConfirm.text) {
      setState(() => _error = 'Les mots de passe ne correspondent pas');
      return;
    }
    if (_motif.text.trim().isEmpty) {
      setState(() => _error = 'Veuillez indiquer le motif de la suppléance');
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final resp = await http.post(
        Uri.parse(ApiConfig.registerUrl),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'username': _username.text.trim(),
          'email': _email.text.trim(),
          'prenom': _prenom.text.trim(),
          'nom': _nom.text.trim(),
          'matricule': _matricule.text.trim(),
          'telephone': _telephone.text.trim(),
          'password': _password.text,
          'role': 'CHEF_UNITE',
          'motif_supplance': _motif.text.trim(),
        }),
      );
      if (resp.statusCode >= 200 && resp.statusCode < 300) {
        setState(() {
          _success = true;
          _loading = false;
        });
      } else {
        String msg;
        try {
          final b = jsonDecode(resp.body) as Map<String, dynamic>;
          msg = b['detail']?.toString() ?? b.values.join(', ');
        } catch (_) {
          msg = 'Erreur ${resp.statusCode}';
        }
        setState(() {
          _error = msg;
          _loading = false;
        });
      }
    } catch (e) {
      setState(() {
        _error = 'Impossible de contacter le serveur : $e';
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_success) {
      return AsecnaAuthScaffold(
        title: 'Inscription envoyée',
        subtitle:
            'La hiérarchie ASECNA a été notifiée. Votre compte sera activé après validation.',
        icon: Icons.verified_user_rounded,
        child: Column(
          children: [
            const Icon(Icons.check_circle_outline,
                color: AppTheme.statusGreen, size: 72),
            const SizedBox(height: 20),
            _primaryButton('Retour à la connexion',
                () => Navigator.of(context).pop()),
          ],
        ),
      );
    }

    return AsecnaAuthScaffold(
      title: 'Inscription (Suppléance)',
      subtitle: "Réservé aux cas où le chef titulaire est indisponible.",
      icon: Icons.person_add_alt_1_rounded,
      child: Form(
        key: _formKey,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Expanded(
                  child: TextFormField(
                    controller: _prenom,
                    decoration: const InputDecoration(
                      labelText: 'Prénom *',
                      prefixIcon: Icon(Icons.person_outline,
                          color: AppTheme.asecnaBlueDark),
                    ),
                    validator: (v) =>
                        (v == null || v.isEmpty) ? 'Requis' : null,
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: TextFormField(
                    controller: _nom,
                    decoration: const InputDecoration(
                      labelText: 'Nom *',
                    ),
                    validator: (v) =>
                        (v == null || v.isEmpty) ? 'Requis' : null,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: TextFormField(
                    controller: _matricule,
                    decoration: const InputDecoration(
                      labelText: 'Matricule',
                      hintText: 'CMR-00XX',
                      prefixIcon: Icon(Icons.badge_outlined,
                          color: AppTheme.asecnaBlueDark),
                    ),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: TextFormField(
                    controller: _telephone,
                    keyboardType: TextInputType.phone,
                    decoration: const InputDecoration(
                      labelText: 'Téléphone',
                      hintText: '+237 ...',
                      prefixIcon: Icon(Icons.phone_outlined,
                          color: AppTheme.asecnaBlueDark),
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _username,
              decoration: const InputDecoration(
                labelText: "Nom d'utilisateur *",
                prefixIcon: Icon(Icons.account_circle_outlined,
                    color: AppTheme.asecnaBlueDark),
              ),
              validator: (v) => (v == null || v.isEmpty) ? 'Requis' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _email,
              keyboardType: TextInputType.emailAddress,
              decoration: const InputDecoration(
                labelText: 'Email *',
                prefixIcon: Icon(Icons.email_outlined,
                    color: AppTheme.asecnaBlueDark),
              ),
              validator: (v) => (v == null || v.isEmpty || !v.contains('@'))
                  ? 'Email invalide'
                  : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _password,
              obscureText: !_showPwd,
              decoration: InputDecoration(
                labelText: 'Mot de passe *',
                prefixIcon: const Icon(Icons.lock_outline,
                    color: AppTheme.asecnaBlueDark),
                suffixIcon: IconButton(
                  icon: Icon(
                      _showPwd ? Icons.visibility_off : Icons.visibility,
                      color: AppTheme.textSecondary),
                  onPressed: () => setState(() => _showPwd = !_showPwd),
                ),
              ),
              validator: (v) => (v == null || v.length < 8)
                  ? 'Min. 8 caractères'
                  : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _passwordConfirm,
              obscureText: !_showPwd,
              decoration: const InputDecoration(
                labelText: 'Confirmer le mot de passe *',
                prefixIcon: Icon(Icons.lock_outline,
                    color: AppTheme.asecnaBlueDark),
              ),
              validator: (v) =>
                  (v == null || v.isEmpty) ? 'Requis' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _motif,
              minLines: 2,
              maxLines: 4,
              decoration: const InputDecoration(
                labelText: 'Motif de la suppléance *',
                hintText:
                    'Ex : le chef titulaire est en maladie longue durée depuis...',
              ),
            ),
            if (_error != null) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: AppTheme.statusRed.withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(
                      color: AppTheme.statusRed.withValues(alpha: 0.3)),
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
            const SizedBox(height: 22),
            _primaryButton(
                _loading ? 'Envoi...' : "S'inscrire (suppléance)", _submit,
                loading: _loading),
            const SizedBox(height: 10),
            TextButton.icon(
              onPressed: () => Navigator.of(context).pop(),
              icon: const Icon(Icons.arrow_back, size: 16),
              label: const Text('Retour à la connexion'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _primaryButton(String label, VoidCallback? onTap,
      {bool loading = false}) {
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(12),
        gradient: const LinearGradient(
          colors: [AppTheme.asecnaBlue, AppTheme.asecnaBlueDark],
        ),
        boxShadow: [
          BoxShadow(
            color: AppTheme.asecnaBlue.withValues(alpha: 0.4),
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: loading ? null : onTap,
          borderRadius: BorderRadius.circular(12),
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 14),
            child: Center(
              child: loading
                  ? const SizedBox(
                      width: 22,
                      height: 22,
                      child: CircularProgressIndicator(
                          color: Colors.white, strokeWidth: 2),
                    )
                  : Text(label,
                      style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.w600,
                          fontSize: 16)),
            ),
          ),
        ),
      ),
    );
  }
}

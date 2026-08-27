import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_scaffold.dart';

/// Ecran de demande de reinitialisation de mot de passe.
/// Envoie username + email + motif optionnel a /api/auth/forgot-password/.
/// La reinitialisation reelle est faite par la RH ASECNA depuis l'admin.
class ForgotPasswordScreen extends StatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  State<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends State<ForgotPasswordScreen> {
  final _usernameCtrl = TextEditingController();
  final _emailCtrl = TextEditingController();
  final _motifCtrl = TextEditingController();
  final _formKey = GlobalKey<FormState>();
  bool _loading = false;
  String? _error;
  bool _success = false;

  @override
  void dispose() {
    _usernameCtrl.dispose();
    _emailCtrl.dispose();
    _motifCtrl.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    if (_usernameCtrl.text.trim().isEmpty && _emailCtrl.text.trim().isEmpty) {
      setState(() => _error =
          "Renseignez au moins un nom d'utilisateur ou un email.");
      return;
    }
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final resp = await http.post(
        Uri.parse(ApiConfig.forgotPasswordUrl),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'username': _usernameCtrl.text.trim(),
          'email': _emailCtrl.text.trim(),
          'motif': _motifCtrl.text.trim(),
        }),
      );
      if (resp.statusCode == 200) {
        setState(() {
          _success = true;
          _loading = false;
        });
      } else {
        String msg = 'Erreur ${resp.statusCode}';
        try {
          msg = (jsonDecode(resp.body) as Map)['detail']?.toString() ?? msg;
        } catch (_) {}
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
    return AsecnaAuthScaffold(
      title: 'Mot de passe oublié',
      subtitle: _success
          ? 'Demande envoyée avec succès.'
          : 'Un administrateur ASECNA vous contactera pour la réinitialisation.',
      icon: _success ? Icons.mark_email_read_rounded : Icons.lock_reset,
      child: _success
          ? Column(
              children: [
                Icon(
                  Icons.check_circle_outline,
                  color: AppTheme.statusGreen,
                  size: 64,
                ),
                const SizedBox(height: 16),
                const Text(
                  "Votre demande a bien été enregistrée. La RH ASECNA vous "
                  "contactera pour vérifier votre identité et vous "
                  "communiquer votre nouveau mot de passe.",
                  textAlign: TextAlign.center,
                  style: TextStyle(color: AppTheme.textSecondary, fontSize: 13),
                ),
                const SizedBox(height: 24),
                _primaryButton(
                    'Retour à la connexion', () => Navigator.of(context).pop()),
              ],
            )
          : Form(
              key: _formKey,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  TextFormField(
                    controller: _usernameCtrl,
                    decoration: const InputDecoration(
                      labelText: "Nom d'utilisateur",
                      prefixIcon: Icon(Icons.person_outline,
                          color: AppTheme.asecnaBlueDark),
                    ),
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _emailCtrl,
                    keyboardType: TextInputType.emailAddress,
                    decoration: const InputDecoration(
                      labelText: 'Email',
                      prefixIcon: Icon(Icons.email_outlined,
                          color: AppTheme.asecnaBlueDark),
                    ),
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _motifCtrl,
                    minLines: 2,
                    maxLines: 4,
                    decoration: const InputDecoration(
                      labelText: 'Motif (facultatif)',
                      hintText: 'Ex : mot de passe oublié depuis 2 jours',
                    ),
                  ),
                  if (_error != null) ...[
                    const SizedBox(height: 12),
                    _errorBox(_error!),
                  ],
                  const SizedBox(height: 20),
                  _primaryButton(
                      _loading ? 'Envoi...' : 'Envoyer la demande', _submit,
                      loading: _loading),
                  const SizedBox(height: 10),
                  TextButton(
                    onPressed: () => Navigator.of(context).pop(),
                    child: const Text('Retour à la connexion'),
                  ),
                ],
              ),
            ),
    );
  }

  Widget _errorBox(String msg) => Container(
        padding: const EdgeInsets.all(10),
        decoration: BoxDecoration(
          color: AppTheme.statusRed.withValues(alpha: 0.1),
          borderRadius: BorderRadius.circular(10),
          border: Border.all(color: AppTheme.statusRed.withValues(alpha: 0.3)),
        ),
        child: Row(children: [
          const Icon(Icons.error_outline,
              color: AppTheme.statusRed, size: 18),
          const SizedBox(width: 8),
          Expanded(
              child: Text(msg,
                  style: const TextStyle(
                      color: AppTheme.statusRed, fontSize: 13))),
        ]),
      );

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
                          color: Colors.white, strokeWidth: 2))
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

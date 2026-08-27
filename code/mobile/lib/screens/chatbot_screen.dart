import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../services/auth_service.dart';
import '../services/chatbot_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';

/// Icone Material Icons associee a chaque categorie (remplace les emojis).
IconData _iconForCategory(String name) {
  switch (name) {
    case 'Effectifs':
      return Icons.people_outline;
    case 'Congés':
    case 'Conges':
      return Icons.beach_access_outlined;
    case 'Missions':
      return Icons.flight_outlined;
    case 'Alertes':
      return Icons.warning_amber_outlined;
    case 'Compétences':
    case 'Competences':
      return Icons.school_outlined;
    case 'Planning':
      return Icons.calendar_today_outlined;
    default:
      return Icons.chat_bubble_outline;
  }
}

Color _colorForCategory(String name) {
  switch (name) {
    case 'Effectifs':
      return AppTheme.asecnaPrimary;
    case 'Congés':
    case 'Conges':
      return AppTheme.statusSuccess;
    case 'Missions':
      return AppTheme.asecnaBlue;
    case 'Alertes':
      return AppTheme.statusDanger;
    case 'Compétences':
    case 'Competences':
      return AppTheme.asecnaOrange;
    case 'Planning':
      return AppTheme.statusPurple;
    default:
      return AppTheme.asecnaMuted;
  }
}

/// Ecran de l'assistant "Tour de Controle" en mode menu guide, style
/// corporate AdminLTE clair.
class ChatbotScreen extends StatefulWidget {
  const ChatbotScreen({super.key});

  @override
  State<ChatbotScreen> createState() => _ChatbotScreenState();
}

class _ChatbotScreenState extends State<ChatbotScreen> {
  bool _loadingCatalog = true;
  String? _loadingCode;
  String? _errorCatalog;
  Map<String, _CategoryBlock> _categories = const {};
  final Map<String, bool> _expanded = {};
  _AnswerData? _answer;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _loadCatalog());
  }

  Future<void> _loadCatalog() async {
    setState(() {
      _loadingCatalog = true;
      _errorCatalog = null;
    });
    try {
      final svc = context.read<ChatbotService>();
      final json = await svc.getQuestions();
      final rawCats = (json['categories'] as Map?) ?? const {};
      final cats = <String, _CategoryBlock>{};
      rawCats.forEach((name, value) {
        if (value is Map) {
          cats['$name'] = _CategoryBlock.fromJson(Map<String, dynamic>.from(value));
        }
      });
      setState(() {
        _categories = cats;
        _loadingCatalog = false;
        if (cats.isNotEmpty) _expanded[cats.keys.first] = true;
      });
    } catch (e) {
      setState(() {
        _errorCatalog = 'Impossible de charger la liste des questions.';
        _loadingCatalog = false;
      });
    }
  }

  Future<void> _ask(String code) async {
    if (_loadingCode != null) return;
    setState(() => _loadingCode = code);
    try {
      final svc = context.read<ChatbotService>();
      final json = await svc.ask(code);
      setState(() {
        _answer = _AnswerData.fromJson(json);
        _loadingCode = null;
      });
    } catch (e) {
      setState(() {
        _loadingCode = null;
        _answer = _AnswerData(
          code: code,
          question: '',
          categorie: null,
          answer: 'Erreur de communication avec le serveur. Reessayez plus tard.',
          data: const [],
          timestamp: DateTime.now(),
        );
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final user = context.watch<AuthService>().user;

    return Scaffold(
      drawer: const AsecnaDrawer(currentRoute: 'chatbot'),
      backgroundColor: AppTheme.asecnaBg,
      appBar: AppBar(
        title: Row(
          children: [
            Container(
              width: 32,
              height: 32,
              decoration: BoxDecoration(
                color: AppTheme.asecnaPrimary,
                borderRadius: BorderRadius.circular(6),
              ),
              child: const Icon(Icons.headset_mic_outlined,
                  color: Colors.white, size: 18),
            ),
            const SizedBox(width: 10),
            const Expanded(
              child: Text('Tour de Contrôle',
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
            ),
          ],
        ),
        actions: [
          if (_answer != null)
            IconButton(
              tooltip: 'Nouvelle question',
              icon: const Icon(Icons.refresh),
              onPressed: () => setState(() => _answer = null),
            ),
        ],
      ),
      body: RefreshIndicator(
        color: AppTheme.asecnaPrimary,
        onRefresh: _loadCatalog,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            if (user != null)
              Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Text(
                  'Bonjour ${user.nomComplet.split(' ').first}, choisissez une catégorie puis une question :',
                  style: const TextStyle(
                      color: AppTheme.asecnaMuted, fontSize: 13),
                ),
              ),

            if (_answer != null) _AnswerCard(answer: _answer!),

            if (_loadingCatalog)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 40),
                child: Center(
                    child: CircularProgressIndicator(
                        color: AppTheme.asecnaPrimary)),
              ),

            if (_errorCatalog != null)
              Container(
                padding: const EdgeInsets.all(12),
                margin: const EdgeInsets.only(bottom: 12),
                decoration: BoxDecoration(
                  color: const Color(0xFFFEECEE),
                  borderRadius: BorderRadius.circular(6),
                  border: Border.all(color: const Color(0xFFF5C2C7)),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.error_outline,
                        color: AppTheme.statusDanger),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(_errorCatalog!,
                          style: const TextStyle(color: Color(0xFF842029))),
                    ),
                  ],
                ),
              ),

            if (!_loadingCatalog)
              ..._categories.entries.map((e) => _CategoryTile(
                    name: e.key,
                    block: e.value,
                    expanded: _expanded[e.key] ?? false,
                    onToggle: () => setState(() {
                      _expanded[e.key] = !(_expanded[e.key] ?? false);
                    }),
                    loadingCode: _loadingCode,
                    selectedCode: _answer?.code,
                    onAsk: _ask,
                  )),
            const SizedBox(height: 40),
          ],
        ),
      ),
    );
  }
}

// ================================================================
// Sub-widgets
// ================================================================
class _CategoryTile extends StatelessWidget {
  final String name;
  final _CategoryBlock block;
  final bool expanded;
  final VoidCallback onToggle;
  final String? loadingCode;
  final String? selectedCode;
  final ValueChanged<String> onAsk;

  const _CategoryTile({
    required this.name,
    required this.block,
    required this.expanded,
    required this.onToggle,
    required this.loadingCode,
    required this.selectedCode,
    required this.onAsk,
  });

  @override
  Widget build(BuildContext context) {
    final catIcon = _iconForCategory(name);
    final catColor = _colorForCategory(name);
    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      decoration: BoxDecoration(
        color: AppTheme.asecnaCard,
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: AppTheme.asecnaBorder),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          InkWell(
            onTap: onToggle,
            borderRadius: BorderRadius.circular(6),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
              child: Row(
                children: [
                  Container(
                    width: 34,
                    height: 34,
                    decoration: BoxDecoration(
                      color: catColor.withValues(alpha: 0.12),
                      borderRadius: BorderRadius.circular(6),
                    ),
                    child: Icon(catIcon, color: catColor, size: 18),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(name,
                            style: const TextStyle(
                                color: AppTheme.asecnaText,
                                fontWeight: FontWeight.w600,
                                fontSize: 14)),
                        Text('${block.questions.length} question(s)',
                            style: const TextStyle(
                                color: AppTheme.asecnaMuted, fontSize: 11)),
                      ],
                    ),
                  ),
                  Icon(
                    expanded ? Icons.keyboard_arrow_down : Icons.keyboard_arrow_right,
                    color: AppTheme.asecnaMuted,
                  ),
                ],
              ),
            ),
          ),
          if (expanded) ...[
            const Divider(
                height: 1, color: AppTheme.asecnaBorder, thickness: 1),
            Column(
              children: block.questions.map((q) {
                final isLoading = loadingCode == q.code;
                final isSelected = selectedCode == q.code;
                return Container(
                  decoration: BoxDecoration(
                    color: isSelected
                        ? AppTheme.asecnaBlueLight
                        : Colors.transparent,
                    border: Border(
                      left: BorderSide(
                        color: isSelected
                            ? AppTheme.asecnaPrimary
                            : Colors.transparent,
                        width: 4,
                      ),
                      bottom: const BorderSide(
                          color: Color(0xFFF1F5F9), width: 1),
                    ),
                  ),
                  child: InkWell(
                    onTap: loadingCode != null ? null : () => onAsk(q.code),
                    child: Padding(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 12, vertical: 10),
                      child: Row(
                        children: [
                          isLoading
                              ? const SizedBox(
                                  width: 14,
                                  height: 14,
                                  child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                      color: AppTheme.asecnaPrimary),
                                )
                              : const Icon(Icons.chat_bubble_outline,
                                  size: 14, color: AppTheme.asecnaMuted),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Text(
                              q.question,
                              style: TextStyle(
                                  color: isSelected
                                      ? AppTheme.asecnaPrimary
                                      : AppTheme.asecnaText,
                                  fontSize: 12.5,
                                  fontWeight: isSelected
                                      ? FontWeight.w600
                                      : FontWeight.w400,
                                  height: 1.35),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                );
              }).toList(),
            ),
          ],
        ],
      ),
    );
  }
}

class _AnswerCard extends StatelessWidget {
  final _AnswerData answer;
  const _AnswerCard({required this.answer});

  @override
  Widget build(BuildContext context) {
    final fmt = DateFormat('dd/MM/yyyy · HH:mm', 'fr_FR');
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      decoration: BoxDecoration(
        color: AppTheme.asecnaCard,
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: AppTheme.asecnaBorder),
        boxShadow: const [
          BoxShadow(
            color: Color(0x0F000000),
            blurRadius: 2,
            offset: Offset(0, 1),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Bandeau titre
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
            decoration: const BoxDecoration(
              color: Color(0xFFF8FAFC),
              border: Border(
                bottom: BorderSide(color: AppTheme.asecnaBorder),
              ),
              borderRadius: BorderRadius.only(
                topLeft: Radius.circular(6),
                topRight: Radius.circular(6),
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (answer.categorie != null)
                  Text(
                    answer.categorie!.toUpperCase(),
                    style: const TextStyle(
                        color: AppTheme.asecnaPrimary,
                        fontSize: 10,
                        fontWeight: FontWeight.bold,
                        letterSpacing: 1.2),
                  ),
                const SizedBox(height: 2),
                Text(
                  answer.question.isEmpty ? '(Réponse)' : answer.question,
                  style: const TextStyle(
                      color: AppTheme.asecnaText,
                      fontWeight: FontWeight.w600,
                      fontSize: 14,
                      height: 1.3),
                ),
                const SizedBox(height: 4),
                Row(
                  children: [
                    const Icon(Icons.access_time,
                        size: 11, color: AppTheme.asecnaMuted),
                    const SizedBox(width: 4),
                    Text(
                      fmt.format(answer.timestamp.toLocal()),
                      style: const TextStyle(
                          fontSize: 10, color: AppTheme.asecnaMuted),
                    ),
                    const SizedBox(width: 6),
                    Text('· ${answer.code}',
                        style: const TextStyle(
                            fontSize: 10,
                            color: AppTheme.asecnaMuted,
                            fontFamily: 'monospace')),
                  ],
                ),
              ],
            ),
          ),
          // Corps reponse
          Padding(
            padding: const EdgeInsets.all(12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: const Color(0xFFF8FAFC),
                    borderRadius: BorderRadius.circular(4),
                    border: Border.all(color: AppTheme.asecnaBorder),
                  ),
                  child: SelectableText(
                    answer.answer,
                    style: const TextStyle(
                        color: AppTheme.asecnaText,
                        fontSize: 12.5,
                        height: 1.5),
                  ),
                ),
                if (answer.data.isNotEmpty) ...[
                  const SizedBox(height: 10),
                  Text(
                    'Détails (${answer.data.length} ligne(s))',
                    style: const TextStyle(
                        color: AppTheme.asecnaMuted,
                        fontSize: 11,
                        fontWeight: FontWeight.w600),
                  ),
                  const SizedBox(height: 4),
                  ...answer.data.take(6).map((row) => _RowMini(row: row)),
                  if (answer.data.length > 6)
                    Padding(
                      padding: const EdgeInsets.only(top: 4),
                      child: Text('… et ${answer.data.length - 6} autre(s)',
                          style: const TextStyle(
                              color: AppTheme.asecnaMuted, fontSize: 10)),
                    ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _RowMini extends StatelessWidget {
  final Map<String, dynamic> row;
  const _RowMini({required this.row});

  String _fmt(dynamic v) {
    if (v == null) return '-';
    if (v is bool) return v ? 'Oui' : 'Non';
    if (v is String) {
      final m = RegExp(r'^(\d{4})-(\d{2})-(\d{2})$').firstMatch(v);
      if (m != null) return '${m.group(3)}/${m.group(2)}/${m.group(1)}';
      return v;
    }
    return '$v';
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(top: 4),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: const Color(0xFFF8FAFC),
        borderRadius: BorderRadius.circular(4),
        border: Border.all(color: AppTheme.asecnaBorder),
      ),
      child: Wrap(
        spacing: 10,
        runSpacing: 2,
        children: row.entries.map((e) {
          return Text(
            '${e.key}: ${_fmt(e.value)}',
            style: const TextStyle(
                color: AppTheme.asecnaText, fontSize: 11),
          );
        }).toList(),
      ),
    );
  }
}

// ================================================================
// Modeles de donnees (parsing JSON)
// ================================================================
class _CategoryBlock {
  final String icone;
  final List<_QuestionItem> questions;
  const _CategoryBlock({required this.icone, required this.questions});
  factory _CategoryBlock.fromJson(Map<String, dynamic> j) => _CategoryBlock(
        icone: (j['icone'] ?? '').toString(),
        questions: ((j['questions'] as List?) ?? [])
            .whereType<Map>()
            .map((q) => _QuestionItem.fromJson(Map<String, dynamic>.from(q)))
            .toList(),
      );
}

class _QuestionItem {
  final String code;
  final String question;
  final int ordre;
  const _QuestionItem({required this.code, required this.question, required this.ordre});
  factory _QuestionItem.fromJson(Map<String, dynamic> j) => _QuestionItem(
        code: (j['code'] ?? '').toString(),
        question: (j['question'] ?? '').toString(),
        ordre: (j['ordre'] is int) ? j['ordre'] as int : 0,
      );
}

class _AnswerData {
  final String code;
  final String question;
  final String? categorie;
  final String answer;
  final List<Map<String, dynamic>> data;
  final DateTime timestamp;
  const _AnswerData({
    required this.code,
    required this.question,
    required this.categorie,
    required this.answer,
    required this.data,
    required this.timestamp,
  });
  factory _AnswerData.fromJson(Map<String, dynamic> j) => _AnswerData(
        code: (j['code'] ?? '').toString(),
        question: (j['question'] ?? '').toString(),
        categorie: j['categorie'] as String?,
        answer: (j['answer'] ?? '').toString(),
        data: ((j['data'] as List?) ?? [])
            .whereType<Map>()
            .map((e) => Map<String, dynamic>.from(e))
            .toList(),
        timestamp:
            DateTime.tryParse(j['timestamp']?.toString() ?? '') ?? DateTime.now(),
      );
}

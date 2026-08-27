import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';

import '../models/conge.dart';
import '../models/solde.dart';
import '../services/auth_service.dart';
import '../services/competences_service.dart';
import '../services/conges_service.dart';
import '../services/heures_service.dart';
import '../services/missions_service.dart';
import '../services/notifications_service.dart';
import '../theme/app_theme.dart';
import '../widgets/asecna_drawer.dart';
import '../widgets/theme_toggle.dart';
import 'chatbot_screen.dart';
import 'competences_screen.dart';
import 'conges_screen.dart';
import 'missions_screen.dart';
import 'notifications_screen.dart';
import 'nouveau_conge_screen.dart';

/// Dashboard mobile — version AGENT.
/// Contenu personnel : mon solde de conges, mes missions, mes competences,
/// mes notifications, actions rapides.
class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  bool _loading = true;

  double _soldeAcquis = 30;
  double _soldePris = 0;
  double _soldeRestant = 0;
  int _mesCongesEnAttente = 0;
  int _mesMissionsEnCours = 0;
  int _mesCompExpirantes = 0;
  int _notifNonLues = 0;
  List<Conge> _prochainsConges = const [];
  Conge? _congeActif; // conge en cours aujourd'hui
  Map<String, dynamic>? _heuresSemaine; // heures cette semaine

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _load());
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    final congesSvc = context.read<CongesService>();
    final missionsSvc = context.read<MissionsService>();
    final compSvc = context.read<CompetencesService>();
    final notifSvc = context.read<NotificationsService>();
    final heuresSvc = context.read<HeuresService>();
    final auth = context.read<AuthService>();
    final empId = auth.user?.employeeId;
    if (empId == null) {
      if (mounted) setState(() => _loading = false);
      return;
    }

    try {
      final results = await Future.wait([
        congesSvc.soldes(employeeId: empId),
        congesSvc.lister(employeeId: empId, statut: 'EN_ATTENTE_CHEF'),
        congesSvc.lister(employeeId: empId, statut: 'VALIDEE'),
        missionsSvc.lister(employeeId: empId, statut: 'EN_COURS'),
        compSvc.expirantes(employeeId: empId),
        notifSvc.lister(onlyUnread: true),
        congesSvc.lister(employeeId: empId, statut: 'EN_CONGE'),
      ]);
      // Heures : appel isole non bloquant (peut echouer sans profil employe)
      Map<String, dynamic>? heures;
      try {
        heures = await heuresSvc.semaineCourante();
      } catch (_) {
        heures = null;
      }
      if (!mounted) return;
      final soldes = (results[0] as List<Solde>);
      final soldeRestant = soldes.isNotEmpty ? soldes.first.soldeRestant : 30.0;
      final soldeAcquis = soldes.isNotEmpty ? soldes.first.soldeAcquis : 30.0;
      final soldePris = soldes.isNotEmpty ? soldes.first.soldePris : 0.0;
      final congesEnCours = results[6] as List<Conge>;
      setState(() {
        _soldeAcquis = soldeAcquis;
        _soldePris = soldePris;
        _soldeRestant = soldeRestant;
        _mesCongesEnAttente = (results[1] as List).length;
        _prochainsConges =
            (results[2] as List<Conge>).take(3).toList();
        _mesMissionsEnCours = (results[3] as List).length;
        _mesCompExpirantes = (results[4] as List).length;
        _notifNonLues = (results[5] as List).length;
        _congeActif = congesEnCours.isNotEmpty ? congesEnCours.first : null;
        _heuresSemaine = heures;
        _loading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthService>();
    final u = auth.user;
    final prenom = u?.prenom.isNotEmpty == true
        ? u!.prenom
        : (u?.nomComplet.split(' ').first ?? 'Agent');
    final unite = u?.uniteNom ?? 'Mon unité';

    return Scaffold(
      drawer: const AsecnaDrawer(currentRoute: 'dashboard'),
      backgroundColor: AppTheme.bgFor(context),
      appBar: AppBar(
        title: const Text('Tableau de bord'),
        actions: const [ThemeToggle()],
      ),
      body: RefreshIndicator(
        onRefresh: _load,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Text(
              'MON ESPACE — $unite'.toUpperCase(),
              style: TextStyle(
                color: AppTheme.mutedFor(context),
                fontSize: 11,
                letterSpacing: 1,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              'Bonjour, $prenom',
              style: TextStyle(
                fontSize: 22,
                fontWeight: FontWeight.bold,
                color: AppTheme.textFor(context),
              ),
            ),
            Divider(height: 24, color: AppTheme.borderFor(context)),

            // ---- Barre de progression du solde congés annuel ----
            _soldeProgressCard(context),
            const SizedBox(height: 16),

            // ---- Heures cette semaine ----
            if (_heuresSemaine != null) ...[
              _heuresCard(context, _heuresSemaine!),
              const SizedBox(height: 16),
            ],

            // Row 1 : Solde congés + Congés en attente
            Row(
              children: [
                Expanded(
                  child: _SmallBox(
                    value: _soldeRestant.toStringAsFixed(0),
                    label: 'Jours de congés restants',
                    icon: Icons.beach_access,
                    color: const Color(0xFF10B981),
                    onTap: () => _go(const CongesScreen()),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: _SmallBox(
                    value: '$_mesCongesEnAttente',
                    label: 'Mes demandes en attente',
                    icon: Icons.access_time,
                    color: const Color(0xFFF59E0B),
                    onTap: () => _go(const CongesScreen()),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            // Row 2 : Missions + Compétences
            Row(
              children: [
                Expanded(
                  child: _SmallBox(
                    value: '$_mesMissionsEnCours',
                    label: 'Missions en cours',
                    icon: Icons.flight,
                    color: const Color(0xFF3B82F6),
                    onTap: () => _go(const MissionsScreen()),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: _SmallBox(
                    value: '$_mesCompExpirantes',
                    label: 'Compétences expirant',
                    icon: Icons.school,
                    color: const Color(0xFFEF4444),
                    onTap: () => _go(const CompetencesScreen()),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 20),

            // Actions rapides
            _sectionCard(
              context,
              title: 'ACTIONS RAPIDES',
              child: Column(
                children: [
                  _actionRow(
                    context,
                    icon: Icons.add_circle_outline,
                    color: const Color(0xFF10B981),
                    label: 'Nouvelle demande de congé',
                    onTap: () => _go(const NouveauCongeScreen()),
                  ),
                  Divider(height: 1, color: AppTheme.borderFor(context)),
                  _actionRow(
                    context,
                    icon: Icons.list_alt_outlined,
                    color: const Color(0xFF3B82F6),
                    label: 'Voir mes congés',
                    onTap: () => _go(const CongesScreen()),
                  ),
                  Divider(height: 1, color: AppTheme.borderFor(context)),
                  _actionRow(
                    context,
                    icon: Icons.notifications_outlined,
                    color: const Color(0xFFF59E0B),
                    label: 'Mes notifications',
                    badge: _notifNonLues > 0 ? '$_notifNonLues' : null,
                    onTap: () => _go(const NotificationsScreen()),
                  ),
                  // Assistant reserve au chef d'unite
                  if (u?.estChefUnite == true) ...[
                    Divider(height: 1, color: AppTheme.borderFor(context)),
                    _actionRow(
                      context,
                      icon: Icons.headset_mic_outlined,
                      color: AppTheme.asecnaPrimary,
                      label: 'Assistant Tour de Contrôle',
                      onTap: () => _go(const ChatbotScreen()),
                    ),
                  ],
                ],
              ),
            ),

            const SizedBox(height: 16),

            // Mes prochains congés validés
            if (_prochainsConges.isNotEmpty)
              _sectionCard(
                context,
                title: 'MES PROCHAINS CONGÉS VALIDÉS',
                child: Column(
                  children: [
                    for (int i = 0; i < _prochainsConges.length; i++) ...[
                      _congeRow(context, _prochainsConges[i]),
                      if (i < _prochainsConges.length - 1)
                        Divider(
                            height: 1,
                            color: AppTheme.borderFor(context),
                            indent: 16,
                            endIndent: 16),
                    ],
                  ],
                ),
              ),

            const SizedBox(height: 24),
            if (_loading)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Text('Chargement...',
                    style: TextStyle(
                        color: AppTheme.mutedFor(context), fontSize: 11),
                    textAlign: TextAlign.center),
              ),
          ],
        ),
      ),
    );
  }

  void _go(Widget screen) {
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => screen));
  }

  Widget _soldeProgressCard(BuildContext ctx) {
    // Si un conge est actuellement en cours, montrer la progression jour par
    // jour du conge en cours. Sinon, montrer le solde annuel.
    if (_congeActif != null) {
      return _congeEnCoursCard(ctx, _congeActif!);
    }
    return _soldeAnnuelCard(ctx);
  }

  /// Card pendant qu'un conge est actif : progression jours ecoules / duree.
  Widget _congeEnCoursCard(BuildContext ctx, Conge c) {
    final today = DateTime.now();
    final totalDays = c.dateFin.difference(c.dateDebut).inDays + 1;
    var elapsed = today.difference(c.dateDebut).inDays + 1;
    if (elapsed < 0) elapsed = 0;
    if (elapsed > totalDays) elapsed = totalDays;
    final remaining = totalDays - elapsed;
    final pct = totalDays == 0 ? 0.0 : (elapsed / totalDays).clamp(0.0, 1.0);
    final pctText = (pct * 100).toStringAsFixed(0);
    final fmt = DateFormat('dd/MM/yyyy', 'fr_FR');

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppTheme.cardFor(ctx),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: const Color(0xFF10B981), width: 1.5),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.symmetric(
                    horizontal: 8, vertical: 4),
                decoration: BoxDecoration(
                  color: const Color(0xFF10B981),
                  borderRadius: BorderRadius.circular(3),
                ),
                child: const Text('EN CONGÉ',
                    style: TextStyle(
                        color: Colors.white,
                        fontSize: 10,
                        fontWeight: FontWeight.bold,
                        letterSpacing: 1)),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                    'Du ${fmt.format(c.dateDebut)} au ${fmt.format(c.dateFin)}',
                    style: TextStyle(
                        color: AppTheme.textFor(ctx),
                        fontSize: 12.5,
                        fontWeight: FontWeight.w600)),
              ),
            ],
          ),
          const SizedBox(height: 14),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('Jour $elapsed / $totalDays',
                  style: TextStyle(
                      color: AppTheme.mutedFor(ctx),
                      fontSize: 12,
                      fontWeight: FontWeight.w500)),
              Text('$pctText %',
                  style: const TextStyle(
                      color: Color(0xFF10B981),
                      fontSize: 13,
                      fontWeight: FontWeight.bold)),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: Container(
              height: 12,
              color: AppTheme.borderFor(ctx),
              child: FractionallySizedBox(
                alignment: Alignment.centerLeft,
                widthFactor: pct,
                child: Container(color: const Color(0xFF10B981)),
              ),
            ),
          ),
          const SizedBox(height: 10),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              _soldeMini(ctx, 'Écoulés', '$elapsed j',
                  const Color(0xFF64748B)),
              _soldeMini(ctx, 'Restants', '$remaining j',
                  const Color(0xFF10B981)),
              _soldeMini(ctx, 'Total', '$totalDays j',
                  const Color(0xFF3B82F6)),
            ],
          ),
        ],
      ),
    );
  }

  /// Card affichee hors conge : solde annuel classique.
  Widget _soldeAnnuelCard(BuildContext ctx) {
    final pct = _soldeAcquis == 0
        ? 0.0
        : (_soldePris / _soldeAcquis).clamp(0.0, 1.0);
    final pctText = (pct * 100).toStringAsFixed(0);
    Color progressColor;
    if (pct < 0.5) {
      progressColor = const Color(0xFF10B981);
    } else if (pct < 0.8) {
      progressColor = const Color(0xFFF59E0B);
    } else {
      progressColor = const Color(0xFFEF4444);
    }

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppTheme.cardFor(ctx),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: AppTheme.borderFor(ctx)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.beach_access_outlined,
                  size: 18, color: AppTheme.asecnaPrimary),
              const SizedBox(width: 8),
              Text('MON SOLDE DE CONGÉS ANNUELS',
                  style: TextStyle(
                      color: AppTheme.textFor(ctx),
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                      letterSpacing: 0.8)),
            ],
          ),
          const SizedBox(height: 14),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                  '${_soldePris.toStringAsFixed(0)} / ${_soldeAcquis.toStringAsFixed(0)} jours pris',
                  style: TextStyle(
                      color: AppTheme.mutedFor(ctx),
                      fontSize: 12,
                      fontWeight: FontWeight.w500)),
              Text('$pctText %',
                  style: TextStyle(
                      color: progressColor,
                      fontSize: 13,
                      fontWeight: FontWeight.bold)),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: Container(
              height: 12,
              color: AppTheme.borderFor(ctx),
              child: FractionallySizedBox(
                alignment: Alignment.centerLeft,
                widthFactor: pct,
                child: Container(color: progressColor),
              ),
            ),
          ),
          const SizedBox(height: 10),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              _soldeMini(ctx, 'Acquis',
                  '${_soldeAcquis.toStringAsFixed(0)} j',
                  const Color(0xFF64748B)),
              _soldeMini(ctx, 'Pris', '${_soldePris.toStringAsFixed(0)} j',
                  progressColor),
              _soldeMini(ctx, 'Restant',
                  '${_soldeRestant.toStringAsFixed(0)} j',
                  const Color(0xFF10B981)),
            ],
          ),
        ],
      ),
    );
  }

  Widget _soldeMini(BuildContext ctx, String label, String value, Color c) {
    return Column(
      children: [
        Text(label,
            style: TextStyle(
                color: AppTheme.mutedFor(ctx),
                fontSize: 10,
                fontWeight: FontWeight.w600,
                letterSpacing: 0.5)),
        const SizedBox(height: 2),
        Text(value,
            style: TextStyle(
                color: c, fontSize: 15, fontWeight: FontWeight.bold)),
      ],
    );
  }

  /// Card : Mes heures cette semaine (barres L-V).
  Widget _heuresCard(BuildContext ctx, Map<String, dynamic> data) {
    final theoriques = (data['theoriques'] as num?)?.toDouble() ?? 0.0;
    final effectuees = (data['effectuees'] as num?)?.toDouble() ?? 0.0;
    final absencesH = (data['absences_heures'] as num?)?.toDouble() ?? 0.0;
    final details = (data['details'] as List?) ?? const [];
    final pct = theoriques == 0
        ? 0.0
        : (effectuees / theoriques).clamp(0.0, 1.0);
    final pctText = (pct * 100).toStringAsFixed(0);

    Color barColor;
    if (pct >= 0.95) {
      barColor = const Color(0xFF10B981);
    } else if (pct >= 0.8) {
      barColor = const Color(0xFFF59E0B);
    } else {
      barColor = const Color(0xFFEF4444);
    }

    // maximum d'heures dans les details (pour l'echelle des barres)
    double maxHeures = 8;
    for (final j in details) {
      final h = ((j as Map)['theoriques'] as num?)?.toDouble() ?? 0;
      if (h > maxHeures) maxHeures = h;
    }
    const joursCourts = ['L', 'M', 'M', 'J', 'V', 'S', 'D'];

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppTheme.cardFor(ctx),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: AppTheme.borderFor(ctx)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.schedule, size: 18, color: AppTheme.asecnaPrimary),
              const SizedBox(width: 8),
              Text('MES HEURES CETTE SEMAINE',
                  style: TextStyle(
                      color: AppTheme.textFor(ctx),
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                      letterSpacing: 0.8)),
            ],
          ),
          const SizedBox(height: 14),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('${effectuees.toStringAsFixed(1)} / ${theoriques.toStringAsFixed(0)} h',
                  style: TextStyle(
                      color: AppTheme.mutedFor(ctx),
                      fontSize: 12,
                      fontWeight: FontWeight.w500)),
              Text('$pctText %',
                  style: TextStyle(
                      color: barColor,
                      fontSize: 13,
                      fontWeight: FontWeight.bold)),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: Container(
              height: 10,
              color: AppTheme.borderFor(ctx),
              child: FractionallySizedBox(
                alignment: Alignment.centerLeft,
                widthFactor: pct,
                child: Container(color: barColor),
              ),
            ),
          ),
          const SizedBox(height: 16),
          // Bar chart jours
          if (details.isNotEmpty)
            SizedBox(
              height: 90,
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.end,
                children: List.generate(details.length, (i) {
                  final j = details[i] as Map;
                  String label = '';
                  final dateStr = j['date']?.toString();
                  if (dateStr != null) {
                    try {
                      final d = DateTime.parse(dateStr);
                      label = joursCourts[d.weekday - 1];
                    } catch (_) {}
                  }
                  final hEff = ((j['effectuees'] as num?)?.toDouble()) ?? 0;
                  final hTh = ((j['theoriques'] as num?)?.toDouble()) ?? 0;
                  final passe = (j['passe'] as bool?) ?? true;
                  final estAbsent = (j['absent'] as bool?) ?? false;
                  final aujourdhui = (j['aujourdhui'] as bool?) ?? false;
                  final ratio = maxHeures == 0 ? 0.0 : (hEff / maxHeures).clamp(0.0, 1.0);
                  final thRatio = maxHeures == 0 ? 0.0 : (hTh / maxHeures).clamp(0.0, 1.0);
                  Color c;
                  if (hTh == 0) {
                    c = const Color(0xFFCBD5E1); // week-end / repos
                  } else if (!passe) {
                    c = const Color(0xFFE2E8F0); // jour futur : pas encore fait
                  } else if (estAbsent) {
                    c = const Color(0xFF94A3B8); // absent (conge/mission/maladie)
                  } else if (hEff >= hTh) {
                    c = const Color(0xFF10B981);
                  } else if (hEff > 0) {
                    c = const Color(0xFFF59E0B);
                  } else {
                    c = const Color(0xFFEF4444);
                  }
                  return Expanded(
                    child: Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 3),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.end,
                        children: [
                          Text('${hEff.toStringAsFixed(0)}h',
                              style: TextStyle(
                                  color: AppTheme.mutedFor(ctx),
                                  fontSize: 9,
                                  fontWeight: FontWeight.w600)),
                          const SizedBox(height: 2),
                          Stack(
                            alignment: Alignment.bottomCenter,
                            children: [
                              // barre theorique (fond)
                              Container(
                                height: 52 * thRatio,
                                decoration: BoxDecoration(
                                  color: AppTheme.borderFor(ctx),
                                  borderRadius: const BorderRadius.vertical(
                                      top: Radius.circular(3)),
                                ),
                              ),
                              // barre effectuee (dessus)
                              Container(
                                height: 52 * ratio,
                                decoration: BoxDecoration(
                                  color: c,
                                  borderRadius: const BorderRadius.vertical(
                                      top: Radius.circular(3)),
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 4),
                          Text(label,
                              style: TextStyle(
                                  color: aujourdhui
                                      ? AppTheme.asecnaPrimary
                                      : AppTheme.mutedFor(ctx),
                                  fontSize: 10,
                                  fontWeight: aujourdhui
                                      ? FontWeight.w800
                                      : FontWeight.w600)),
                        ],
                      ),
                    ),
                  );
                }),
              ),
            ),
          if (absencesH > 0) ...[
            const SizedBox(height: 10),
            Row(
              children: [
                Icon(Icons.info_outline,
                    size: 13, color: AppTheme.mutedFor(ctx)),
                const SizedBox(width: 4),
                Text('${absencesH.toStringAsFixed(1)} h d\'absence déduites',
                    style: TextStyle(
                        color: AppTheme.mutedFor(ctx),
                        fontSize: 11,
                        fontStyle: FontStyle.italic)),
              ],
            ),
          ],
        ],
      ),
    );
  }

  Widget _sectionCard(BuildContext ctx,
      {required String title, required Widget child}) {
    return Container(
      decoration: BoxDecoration(
        color: AppTheme.cardFor(ctx),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: AppTheme.borderFor(ctx)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 14, 16, 12),
            child: Text(title,
                style: TextStyle(
                    color: AppTheme.textFor(ctx),
                    fontSize: 12,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 1)),
          ),
          Divider(height: 1, color: AppTheme.borderFor(ctx)),
          child,
        ],
      ),
    );
  }

  Widget _actionRow(BuildContext ctx,
      {required IconData icon,
      required Color color,
      required String label,
      String? badge,
      required VoidCallback onTap}) {
    return InkWell(
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
        child: Row(
          children: [
            Container(
              width: 34,
              height: 34,
              decoration: BoxDecoration(
                color: color.withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(6),
              ),
              child: Icon(icon, color: color, size: 18),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Text(label,
                  style: TextStyle(
                      color: AppTheme.textFor(ctx),
                      fontSize: 13,
                      fontWeight: FontWeight.w500)),
            ),
            if (badge != null)
              Container(
                padding: const EdgeInsets.symmetric(
                    horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color: const Color(0xFFEF4444),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(badge,
                    style: const TextStyle(
                        color: Colors.white,
                        fontSize: 11,
                        fontWeight: FontWeight.bold)),
              ),
            const SizedBox(width: 8),
            Icon(Icons.chevron_right,
                color: AppTheme.mutedFor(ctx), size: 18),
          ],
        ),
      ),
    );
  }

  Widget _congeRow(BuildContext ctx, Conge c) {
    final fmt = DateFormat('dd/MM/yy', 'fr_FR');
    final debut = fmt.format(c.dateDebut);
    final fin = fmt.format(c.dateFin);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      child: Row(
        children: [
          const Icon(Icons.event_available_outlined,
              color: Color(0xFF10B981), size: 18),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('$debut → $fin',
                    style: TextStyle(
                        color: AppTheme.textFor(ctx),
                        fontSize: 13,
                        fontWeight: FontWeight.w600)),
                Text(c.typeCongeLibelle.isNotEmpty
                        ? c.typeCongeLibelle
                        : 'Congé annuel',
                    style: TextStyle(
                        color: AppTheme.mutedFor(ctx), fontSize: 11)),
              ],
            ),
          ),
          Text('${c.nbJours.toStringAsFixed(0)} j',
              style: TextStyle(
                  color: AppTheme.textFor(ctx),
                  fontSize: 12,
                  fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }
}

class _SmallBox extends StatelessWidget {
  final String value;
  final String label;
  final IconData icon;
  final Color color;
  final VoidCallback onTap;

  const _SmallBox({
    required this.value,
    required this.label,
    required this.icon,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(6),
      child: Container(
        decoration: BoxDecoration(
          color: color,
          borderRadius: BorderRadius.circular(6),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Padding(
              padding: const EdgeInsets.all(14),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(value,
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 30,
                              fontWeight: FontWeight.bold,
                              height: 1,
                            )),
                        const SizedBox(height: 6),
                        Text(label,
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 12,
                              fontWeight: FontWeight.w500,
                            )),
                      ],
                    ),
                  ),
                  Icon(icon, size: 36, color: Colors.white.withValues(alpha: 0.55)),
                ],
              ),
            ),
            Container(
              decoration: BoxDecoration(
                color: Colors.black.withValues(alpha: 0.10),
                borderRadius: const BorderRadius.only(
                  bottomLeft: Radius.circular(6),
                  bottomRight: Radius.circular(6),
                ),
              ),
              padding: const EdgeInsets.symmetric(vertical: 6),
              child: const Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text('Voir',
                      style: TextStyle(
                          color: Colors.white,
                          fontSize: 11,
                          fontWeight: FontWeight.w600)),
                  SizedBox(width: 4),
                  Icon(Icons.arrow_forward, size: 12, color: Colors.white),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

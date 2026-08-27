/// Notification in-app (aligne sur backend/apps/notifications/models.py).
class AppNotification {
  final int id;
  final String type;
  final String titre;
  final String contenu;
  final bool lue;
  final bool favorite;
  final DateTime dateEnvoi;

  AppNotification({
    required this.id,
    required this.type,
    required this.titre,
    required this.contenu,
    required this.lue,
    required this.favorite,
    required this.dateEnvoi,
  });

  factory AppNotification.fromJson(Map<String, dynamic> j) => AppNotification(
        id: (j['id'] as num).toInt(),
        type: (j['type_notification'] ?? j['type'] ?? '') as String,
        titre: (j['titre'] ?? '') as String,
        contenu: (j['contenu'] ?? '') as String,
        lue: j['lue'] == true,
        favorite: j['is_favorite'] == true,
        dateEnvoi: DateTime.tryParse(j['date_envoi']?.toString() ?? '') ??
            DateTime.now(),
      );

  /// Icone Material selon le type
  String get iconKey {
    final t = type.toUpperCase();
    if (t.contains('CONGE')) return 'CONGE';
    if (t.contains('MISSION')) return 'MISSION';
    if (t.contains('COULISSEMENT')) return 'COULISSEMENT';
    if (t.contains('COMPETENCE') || t.contains('CERTIF')) return 'CERTIF';
    if (t.contains('MALADIE')) return 'MALADIE';
    if (t.contains('CONFLIT')) return 'ALERT';
    return 'INFO';
  }
}

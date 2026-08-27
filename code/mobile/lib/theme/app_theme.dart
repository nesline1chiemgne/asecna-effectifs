import 'package:flutter/material.dart';

/// Theme ASECNA Effectifs mobile - Style AdminLTE / corporate clair,
/// aligne 1:1 avec le nouveau design du frontend web (tailwind.config.js).
class AppTheme {
  AppTheme._();

  // ---------------------------------------------------------------------------
  // Palette corporate (style AdminLTE / Bootstrap 5)
  // ---------------------------------------------------------------------------
  static const Color asecnaBg      = Color(0xFFF6F9FC); // fond page
  static const Color asecnaCard    = Color(0xFFFFFFFF); // cards / sidebar
  static const Color asecnaBorder  = Color(0xFFDEE2E6); // bordures neutres
  static const Color asecnaText    = Color(0xFF212529); // presque noir
  static const Color asecnaMuted   = Color(0xFF6C757D); // gris moyen

  static const Color asecnaPrimary     = Color(0xFF0D47A1); // bleu ASECNA profond
  static const Color asecnaPrimaryHover = Color(0xFF0B3E8F);
  static const Color asecnaBlue        = Color(0xFF1976D2); // bleu moyen
  static const Color asecnaBlueLight   = Color(0xFFE7F0FE); // fond item actif
  static const Color asecnaOrange      = Color(0xFFF57C00); // accent orange sobre

  // Etats Bootstrap
  static const Color statusSuccess = Color(0xFF198754);
  static const Color statusDanger  = Color(0xFFDC3545);
  static const Color statusWarning = Color(0xFFFFC107);
  static const Color statusInfo    = Color(0xFF0DCAF0);

  // ---------------------------------------------------------------------------
  // Alias LEGACY (conserves pour ne pas casser tous les ecrans existants).
  // Volontairement remappees vers la nouvelle palette corporate claire.
  // ---------------------------------------------------------------------------
  static const Color asecnaBlueDark    = asecnaPrimary;
  static const Color asecnaBlueLegacy  = asecnaBlue;
  static const Color asecnaGold        = asecnaOrange;
  static const Color asecnaGoldLight   = Color(0xFFFFB74D);
  static const Color asecnaNavy        = asecnaBg;         // ex fond sombre -> maintenant clair
  static const Color asecnaNavySoft    = Color(0xFFEEF2F7);
  static const Color asecnaSurface     = asecnaCard;       // ex card sombre -> maintenant blanc
  static const Color asecnaSurfaceLight = asecnaCard;
  static const Color asecnaCream       = asecnaBg;
  static const Color asecnaCreamSoft   = Color(0xFFEEF2F7);

  static const Color primary          = asecnaPrimary;
  static const Color primaryDark      = asecnaPrimaryHover;
  static const Color accent           = asecnaOrange;
  static const Color background       = asecnaBg;
  static const Color surface          = asecnaCard;
  static const Color surfaceElevated  = Color(0xFFF1F5F9);
  static const Color textPrimary      = asecnaText;
  static const Color textSecondary    = asecnaMuted;
  static const Color textMuted        = Color(0xFF94A3B8);
  static const Color borderDark       = asecnaBorder; // ex bordure sombre -> maintenant claire

  // Statuts badges (alias)
  static const Color statusAmber  = statusWarning;
  static const Color statusGreen  = statusSuccess;
  static const Color statusRed    = statusDanger;
  static const Color statusBlue   = asecnaBlue;
  static const Color statusGray   = asecnaMuted;
  static const Color statusPurple = Color(0xFF6F42C1);

  // ---------------------------------------------------------------------------
  // ThemeData - LIGHT corporate
  // ---------------------------------------------------------------------------
  static ThemeData light() {
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.light,
      colorScheme: const ColorScheme.light(
        primary: asecnaPrimary,
        secondary: asecnaOrange,
        surface: asecnaCard,
        onPrimary: Colors.white,
        onSecondary: Colors.white,
        onSurface: asecnaText,
        error: statusDanger,
      ),
      scaffoldBackgroundColor: asecnaBg,
      canvasColor: asecnaCard,
      dividerColor: asecnaBorder,
      appBarTheme: const AppBarTheme(
        backgroundColor: asecnaCard,
        foregroundColor: asecnaPrimary,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: false,
        iconTheme: IconThemeData(color: asecnaPrimary),
        titleTextStyle: TextStyle(
          color: asecnaPrimary,
          fontSize: 17,
          fontWeight: FontWeight.w600,
        ),
        systemOverlayStyle: null,
        shape: Border(bottom: BorderSide(color: asecnaBorder, width: 1)),
      ),
      cardTheme: CardThemeData(
        color: asecnaCard,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(6),
          side: const BorderSide(color: asecnaBorder),
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: asecnaPrimary,
          foregroundColor: Colors.white,
          elevation: 0,
          padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 20),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
          textStyle: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: asecnaPrimary,
          side: const BorderSide(color: asecnaBorder),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(foregroundColor: asecnaPrimary),
      ),
      iconTheme: const IconThemeData(color: asecnaText),
      textTheme: const TextTheme(
        displayLarge: TextStyle(color: asecnaText),
        displayMedium: TextStyle(color: asecnaText),
        displaySmall: TextStyle(color: asecnaText),
        headlineLarge: TextStyle(color: asecnaText, fontWeight: FontWeight.w600),
        headlineMedium: TextStyle(color: asecnaText, fontWeight: FontWeight.w600),
        headlineSmall: TextStyle(color: asecnaText, fontWeight: FontWeight.w600),
        titleLarge: TextStyle(color: asecnaText, fontWeight: FontWeight.w600),
        titleMedium: TextStyle(color: asecnaText, fontWeight: FontWeight.w600),
        titleSmall: TextStyle(color: asecnaText, fontWeight: FontWeight.w600),
        bodyLarge: TextStyle(color: asecnaText),
        bodyMedium: TextStyle(color: asecnaText),
        bodySmall: TextStyle(color: asecnaMuted),
        labelLarge: TextStyle(color: asecnaText),
        labelMedium: TextStyle(color: asecnaMuted),
        labelSmall: TextStyle(color: asecnaMuted),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: asecnaCard,
        labelStyle: const TextStyle(color: asecnaMuted),
        hintStyle: const TextStyle(color: Color(0xFF94A3B8)),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(6),
          borderSide: const BorderSide(color: asecnaBorder),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(6),
          borderSide: const BorderSide(color: asecnaBorder),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(6),
          borderSide: const BorderSide(color: asecnaBlue, width: 1.5),
        ),
      ),
      chipTheme: ChipThemeData(
        backgroundColor: const Color(0xFFF1F5F9),
        selectedColor: asecnaBlueLight,
        side: const BorderSide(color: asecnaBorder),
        labelStyle: const TextStyle(
            fontSize: 12, fontWeight: FontWeight.w600, color: asecnaText),
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: asecnaCard,
        titleTextStyle: const TextStyle(
            color: asecnaText, fontSize: 17, fontWeight: FontWeight.bold),
        contentTextStyle: const TextStyle(color: asecnaMuted, fontSize: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
      ),
      dividerTheme: const DividerThemeData(color: asecnaBorder, thickness: 1),
      snackBarTheme: const SnackBarThemeData(
        backgroundColor: asecnaText,
        contentTextStyle: TextStyle(color: Colors.white),
      ),
      drawerTheme: const DrawerThemeData(
        backgroundColor: asecnaCard,
      ),
      progressIndicatorTheme: const ProgressIndicatorThemeData(
        color: asecnaPrimary,
      ),
    );
  }

  // ---------------------------------------------------------------------------
  // Palette DARK (aligne 1:1 sur html.dark du frontend web / Tailwind slate)
  // ---------------------------------------------------------------------------
  static const Color darkBg      = Color(0xFF0F172A); // slate-900
  static const Color darkCard    = Color(0xFF1E293B); // slate-800
  static const Color darkBorder  = Color(0xFF334155); // slate-700
  static const Color darkText    = Color(0xFFF1F5F9); // slate-100
  static const Color darkMuted   = Color(0xFF94A3B8); // slate-400

  /// ThemeData DARK
  static ThemeData dark() {
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      colorScheme: const ColorScheme.dark(
        primary: asecnaPrimary,
        secondary: asecnaOrange,
        surface: darkCard,
        onPrimary: Colors.white,
        onSecondary: Colors.white,
        onSurface: darkText,
        error: statusDanger,
      ),
      scaffoldBackgroundColor: darkBg,
      canvasColor: darkCard,
      appBarTheme: const AppBarTheme(
        backgroundColor: darkCard,
        foregroundColor: darkText,
        elevation: 0.5,
        centerTitle: false,
        titleTextStyle: TextStyle(
            color: darkText, fontSize: 17, fontWeight: FontWeight.w600),
        iconTheme: IconThemeData(color: darkText),
      ),
      cardTheme: CardThemeData(
        color: darkCard,
        elevation: 0,
        shape: RoundedRectangleBorder(
          side: const BorderSide(color: darkBorder),
          borderRadius: BorderRadius.circular(6),
        ),
      ),
      textTheme: const TextTheme(
        bodyMedium: TextStyle(color: darkText),
        bodyLarge: TextStyle(color: darkText),
        bodySmall: TextStyle(color: darkMuted),
        titleLarge: TextStyle(color: darkText, fontWeight: FontWeight.w600),
        titleMedium: TextStyle(color: darkText, fontWeight: FontWeight.w600),
        titleSmall: TextStyle(color: darkText),
        labelLarge: TextStyle(color: darkText),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: darkCard,
        hintStyle: const TextStyle(color: darkMuted),
        labelStyle: const TextStyle(color: darkMuted),
        contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(6),
          borderSide: const BorderSide(color: darkBorder),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(6),
          borderSide: const BorderSide(color: darkBorder),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(6),
          borderSide: const BorderSide(color: asecnaPrimary, width: 1.5),
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: asecnaPrimary,
          foregroundColor: Colors.white,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          shape:
              RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
          elevation: 0,
        ),
      ),
      dividerTheme: const DividerThemeData(color: darkBorder, thickness: 1),
      drawerTheme: const DrawerThemeData(backgroundColor: darkCard),
      dialogTheme: DialogThemeData(
        backgroundColor: darkCard,
        titleTextStyle: const TextStyle(
            color: darkText, fontSize: 17, fontWeight: FontWeight.bold),
        contentTextStyle: const TextStyle(color: darkMuted, fontSize: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
      ),
      progressIndicatorTheme:
          const ProgressIndicatorThemeData(color: asecnaPrimary),
    );
  }

  /// Retourne un Color adapte selon le mode courant (helper pour widgets
  /// qui doivent explicitement gerer light + dark).
  static Color bgFor(BuildContext ctx) =>
      Theme.of(ctx).brightness == Brightness.dark ? darkBg : asecnaBg;
  static Color cardFor(BuildContext ctx) =>
      Theme.of(ctx).brightness == Brightness.dark ? darkCard : asecnaCard;
  static Color borderFor(BuildContext ctx) =>
      Theme.of(ctx).brightness == Brightness.dark ? darkBorder : asecnaBorder;
  static Color textFor(BuildContext ctx) =>
      Theme.of(ctx).brightness == Brightness.dark ? darkText : asecnaText;
  static Color mutedFor(BuildContext ctx) =>
      Theme.of(ctx).brightness == Brightness.dark ? darkMuted : asecnaMuted;

  /// (Legacy) gradient login - remplace par un simple degrade clair.
  static LinearGradient get overlayLoginGradient => const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [
          Color(0xFFF6F9FC),
          Color(0xFFEEF2F7),
        ],
      );

  /// Couleur du badge selon le statut (aligne CongesPage.tsx).
  static Color badgeColor(String statut) {
    switch (statut) {
      case 'EN_ATTENTE_CHEF':
      case 'EN_ATTENTE_RH':
      case 'EN_ATTENTE':
      case 'BROUILLON':
        return statusWarning;
      case 'VALIDEE':
        return statusSuccess;
      case 'EN_CONGE':
      case 'EN_COURS':
        return asecnaBlue;
      case 'TERMINEE':
      case 'ANNULEE':
        return asecnaMuted;
      case 'REJETEE':
      case 'REFUSEE':
        return statusDanger;
      case 'PROPOSITION_COULISSEMENT':
        return statusPurple;
      default:
        return asecnaMuted;
    }
  }
}

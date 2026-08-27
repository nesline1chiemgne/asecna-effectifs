import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'package:provider/provider.dart';

import 'screens/dashboard_screen.dart';
import 'screens/login_screen.dart';
import 'widgets/responsive_shell.dart';
import 'services/api_client.dart';
import 'services/auth_service.dart';
import 'services/chatbot_service.dart';
import 'services/competences_service.dart';
import 'services/conges_service.dart';
import 'services/coulissement_service.dart';
import 'services/heures_service.dart';
import 'services/missions_service.dart';
import 'services/notifications_service.dart';
import 'services/permissions_service.dart';
import 'services/theme_service.dart';
import 'theme/app_theme.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await initializeDateFormatting('fr_FR', null);
  runApp(const AsecnaMobileApp());
}

class AsecnaMobileApp extends StatelessWidget {
  const AsecnaMobileApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => ThemeService()..bootstrap()),
        ChangeNotifierProvider(create: (_) => AuthService()..bootstrap()),
        ProxyProvider<AuthService, ApiClient>(
          update: (_, auth, __) => ApiClient(auth),
        ),
        ProxyProvider<ApiClient, CongesService>(
          update: (_, api, __) => CongesService(api),
        ),
        ProxyProvider<ApiClient, MissionsService>(
          update: (_, api, __) => MissionsService(api),
        ),
        ProxyProvider<ApiClient, CoulissementService>(
          update: (_, api, __) => CoulissementService(api),
        ),
        ProxyProvider<ApiClient, CompetencesService>(
          update: (_, api, __) => CompetencesService(api),
        ),
        ProxyProvider<ApiClient, NotificationsService>(
          update: (_, api, __) => NotificationsService(api),
        ),
        ProxyProvider<ApiClient, ChatbotService>(
          update: (_, api, __) => ChatbotService(api),
        ),
        ProxyProvider<ApiClient, HeuresService>(
          update: (_, api, __) => HeuresService(api),
        ),
        ProxyProvider<ApiClient, PermissionsService>(
          update: (_, api, __) => PermissionsService(api),
        ),
      ],
      child: Consumer<ThemeService>(
        builder: (context, themeSvc, _) => MaterialApp(
        title: 'ASECNA Effectifs',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.light(),
        darkTheme: AppTheme.dark(),
        themeMode: themeSvc.mode,
        localizationsDelegates: const [
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        supportedLocales: const [Locale('fr', 'FR'), Locale('en', 'US')],
        home: const _AuthGate(),
        ),
      ),
    );
  }
}

/// Route root : redirige vers LoginScreen si non authentifie,
/// sinon vers le DashboardScreen. Reagit aux notifications du AuthService.
class _AuthGate extends StatelessWidget {
  const _AuthGate();

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthService>();
    if (!auth.initialized) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator()),
      );
    }
    if (!auth.isAuthenticated) return const LoginScreen();
    return const ResponsiveShell(
      currentRoute: 'dashboard',
      child: DashboardScreen(),
    );
  }
}

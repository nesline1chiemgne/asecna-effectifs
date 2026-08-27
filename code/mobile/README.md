# ASECNA Effectifs — Application Mobile (Flutter)

Application mobile Flutter destinée aux **agents ASECNA** pour consulter
et gérer leurs congés, missions et notifications depuis leur smartphone.
Utilise le backend Django REST existant (`code/backend`).

## Fonctionnalités V1 (rôle Employé)

- **Connexion sécurisée** JWT (SimpleJWT) avec refresh automatique
- **Dashboard** : soldes de congé, prochain congé, prochaine mission,
  compteurs congés/missions en cours
- **Mes congés** : liste filtrable par statut (En attente / Validés à
  venir / En cours / Terminés / Rejetés / Coulissement)
- **Nouvelle demande de congé** avec règle métier :
  - Congé annuel = 30 jours strict en un seul bloc
  - Auto-remplissage `date_fin = date_debut + 29j`
- **Mes missions** : filtrable par statut
- **Mon profil** : identité, unité, régime de travail
- **Déconnexion** avec purge du keystore natif

## Logique de statuts alignée avec le backend

Les statuts affichés sont **calculés dynamiquement côté serializer Django** :

| Statut BDD | Condition dates | Statut affiché mobile |
|:---|:---|:---|
| `validee` | `date_fin < today` | **TERMINEE** |
| `validee`/`en_cours` | `date_debut ≤ today ≤ date_fin` | **EN_CONGE** |
| `validee` | `date_debut > today` | **VALIDEE** (à venir) |
| `en_attente` | — | **EN_ATTENTE_CHEF** |
| `refusee` | — | **REJETEE** |

L'application mobile n'a **aucun calcul à refaire** : elle affiche ce
que le backend renvoie via `LeaveRequestSerializer.to_representation`.

## Prérequis

- Flutter SDK ≥ 3.19 (`flutter --version`)
- Android Studio ou VS Code + extension Flutter/Dart
- Backend Django lancé (`python manage.py runserver 8000`)

## Configuration

Éditer `lib/config/api_config.dart` :

- **Émulateur Android** : `http://10.0.2.2:8000` (auto-détecté)
- **Simulateur iOS** : `http://localhost:8000` (auto-détecté)
- **Device physique** : renseigner `physicalDeviceHost` avec l'IP LAN du PC
  (ex. `192.168.1.42`) et vérifier que le PC et le téléphone sont sur le
  même WiFi. Le backend doit écouter sur `0.0.0.0` :
  ```
  python manage.py runserver 0.0.0.0:8000
  ```

## Démarrer

```bash
# 1) Installer les dépendances Dart
flutter pub get

# 2) Vérifier que le backend Django tourne sur :8000
cd ../backend && python manage.py runserver 8000

# 3) Lancer l'app mobile
cd ../mobile
flutter run                        # sur l'émulateur/device connecté
flutter run -d chrome              # dans le navigateur (démo)
flutter run --release              # build optimisé
```

## Générer un APK Android

```bash
flutter build apk --release
# Fichier généré : build/app/outputs/flutter-apk/app-release.apk
```

## Structure du projet

```
lib/
├── main.dart                     # Point d'entrée + Providers
├── config/api_config.dart        # baseUrl auto selon plateforme
├── models/                       # AppUser, Conge, Mission, Solde
├── services/                     # AuthService (JWT), ApiClient, CongesService, MissionsService
├── theme/app_theme.dart          # Palette ASECNA + couleurs badge
├── widgets/statut_badge.dart     # Badge visuel de statut
└── screens/                      # Login, Dashboard, Congés, NouveauConge, Missions, Profil
```

## Sécurité

- Les tokens JWT sont stockés dans `flutter_secure_storage` (Keystore
  Android / Keychain iOS)
- Le refresh est transparent : un `401` déclenche un `POST /token/refresh/`
  puis un retry
- La déconnexion purge tous les tokens

## Compte de démonstration

```
Nom d'utilisateur : jean.kameni
Mot de passe      : (voir seed_asecna)
```

## Roadmap V2

- Notifications push (Firebase Cloud Messaging)
- Mode chef d'unité : valider/refuser à distance
- Mode hors ligne (mise en cache local)
- Chatbot IA embarqué (via FastAPI:8001)

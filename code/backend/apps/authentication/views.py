"""Vues pour l'authentification."""
from datetime import date
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User
from .serializers import UserSerializer


class ForgotPasswordView(APIView):
    """
    Demande de reinitialisation de mot de passe.

    Enregistre une demande sous forme de notification pour la
    hierarchie (superusers), qui contactera l'agent pour valider
    l'identite et generer un nouveau mot de passe. Cette approche
    est adaptee au contexte ASECNA (pas d'envoi d'email direct depuis
    l'app cliente : la RH doit valider physiquement la demande).
    """
    permission_classes = [AllowAny]

    def post(self, request):
        username = (request.data.get('username') or '').strip()
        email = (request.data.get('email') or '').strip()
        motif = (request.data.get('motif') or '').strip()

        if not username and not email:
            return Response(
                {'detail': "Renseignez au moins un nom d'utilisateur ou un email."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Recherche user pour context (sans jamais reveler s'il existe -
        # anti-enumeration : reponse identique dans tous les cas)
        user = None
        try:
            if username:
                user = User.objects.filter(username__iexact=username).first()
            if not user and email:
                user = User.objects.filter(email__iexact=email).first()
        except Exception:
            user = None

        # Notifier la hierarchie
        try:
            from apps.notifications.models import Notification
            for admin in User.objects.filter(is_superuser=True):
                Notification.objects.create(
                    user=admin,
                    type_notification='DEMANDE_RESET_PWD',
                    titre='Demande de reinitialisation de mot de passe',
                    contenu=(
                        f"Un agent demande la reinitialisation de son mot de passe. "
                        f"Username fourni : {username or '(non renseigne)'}. "
                        f"Email fourni : {email or '(non renseigne)'}. "
                        f"Motif : {motif or '(non renseigne)'}. "
                        f"{'Utilisateur trouve en BDD (id=' + str(user.id) + ').' if user else 'Utilisateur non trouve.'} "
                        f"Contacter l'agent puis reinitialiser depuis l'admin Django."
                    ),
                    metadata={
                        'username': username,
                        'email': email,
                        'user_id': user.id if user else None,
                    },
                )
        except Exception as e:
            print(f"[FORGOT] Notification non envoyee : {e}")

        # Reponse toujours identique pour eviter l'enumeration
        return Response(
            {
                'detail': (
                    'Demande enregistree. Un administrateur ASECNA va vous '
                    'contacter pour la reinitialisation.'
                )
            },
            status=status.HTTP_200_OK,
        )


class MeView(APIView):
    """Retourne le profil de l'utilisateur connecte."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class LogoutView(APIView):
    """Invalide le refresh token."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception:
            return Response(status=status.HTTP_400_BAD_REQUEST)


class RegisterView(APIView):
    """
    Inscription d'un chef d'unite suppleant.

    Cas d'usage : le chef titulaire est indisponible (maladie longue, mutation),
    un autre employe designe par la hierarchie ASECNA peut s'inscrire pour
    prendre le relais. La demande est enregistree avec un motif et soumise
    a validation.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        required = ['username', 'email', 'prenom', 'nom', 'password']
        missing = [f for f in required if not data.get(f)]
        if missing:
            return Response(
                {'detail': f"Champs requis manquants : {', '.join(missing)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Verifier unicite username
        if User.objects.filter(username=data['username']).exists():
            return Response(
                {'detail': "Ce nom d'utilisateur est deja pris."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Verifier unicite email
        if User.objects.filter(email=data['email']).exists():
            return Response(
                {'detail': "Cet email est deja utilise."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Verifier longueur mot de passe
        if len(data['password']) < 8:
            return Response(
                {'detail': "Le mot de passe doit contenir au moins 8 caracteres."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Creer le user en mode INACTIF : la hierarchie ASECNA doit valider
        # avant que le supplent puisse se connecter
        user = User.objects.create(
            username=data['username'],
            email=data['email'],
            prenom=data['prenom'],
            nom=data['nom'],
            matricule=data.get('matricule', ''),
            telephone=data.get('telephone', ''),
            role=data.get('role', 'CHEF_UNITE'),
            is_active=False,  # bloque jusqu'a validation par la hierarchie
        )
        user.set_password(data['password'])
        user.save()

        # Stocker le motif et notifier la hierarchie
        motif = data.get('motif_supplance', '')
        print(f"[REGISTER] Suppléance demandée par {user.username} — motif : {motif}")

        # Notification a tous les superusers (la hierarchie ASECNA)
        try:
            from apps.notifications.models import Notification
            for admin in User.objects.filter(is_superuser=True):
                Notification.objects.create(
                    user=admin,
                    type_notification='INSCRIPTION_SUPPLEANCE',
                    titre=f"Demande de suppléance : {user.nom_complet}",
                    contenu=(
                        f"{user.nom_complet} ({user.matricule}) demande l'accès suppléance. "
                        f"Motif : {motif}. "
                        f"Connectez-vous à l'admin Django pour valider (activer le compte)."
                    ),
                    metadata={'user_id': user.id, 'username': user.username},
                )
        except Exception as e:
            print(f"[REGISTER] Notification non envoyée : {e}")

        return Response(
            {
                'detail': (
                    "Inscription enregistree. La hierarchie ASECNA a ete notifiee. "
                    "Votre compte sera active apres validation."
                ),
                'username': user.username,
                'matricule': user.matricule,
                'statut': 'EN_ATTENTE_VALIDATION',
            },
            status=status.HTTP_201_CREATED,
        )

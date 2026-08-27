"""Vues REST pour l'app horaires (Maladies, Permissions, Alternance, Rappels)."""
from rest_framework import viewsets
from .models import (
    QuartAlternanceHebdo, PermissionType, PermissionRequest,
    Maladie, RappelProactifIA,
)
from .serializers import (
    QuartAlternanceHebdoSerializer, PermissionTypeSerializer,
    PermissionRequestSerializer, MaladieSerializer,
    RappelProactifIASerializer,
)


class QuartAlternanceHebdoViewSet(viewsets.ModelViewSet):
    queryset = QuartAlternanceHebdo.objects.select_related('employee__user')
    serializer_class = QuartAlternanceHebdoSerializer
    filterset_fields = ['employee', 'annee', 'statut_conformite']


class PermissionTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """Catalogue lecture seule des types de permissions."""
    queryset = PermissionType.objects.all().order_by('categorie', 'code')
    serializer_class = PermissionTypeSerializer


class PermissionRequestViewSet(viewsets.ModelViewSet):
    queryset = PermissionRequest.objects.select_related(
        'employee__user', 'permission_type', 'valide_par',
    ).order_by('-created_at')
    serializer_class = PermissionRequestSerializer
    filterset_fields = ['employee', 'statut', 'permission_type']

    def perform_create(self, serializer):
        serializer.save()


class MaladieViewSet(viewsets.ModelViewSet):
    """
    Les agents (role EMPLOYE) NE PEUVENT PAS demander de conge maladie.
    Seuls le chef d'unite, l'administrateur ou un superviseur peuvent
    declarer une maladie (sur presentation d'un certificat medical).
    L'agent, lui, ne peut demander qu'une permission exceptionnelle
    (mariage, naissance, deces) via l'app mobile ou web.
    """
    queryset = Maladie.objects.select_related(
        'employee__user', 'leave_request_interrompu', 'declaree_par',
    ).order_by('-date_debut')
    serializer_class = MaladieSerializer
    filterset_fields = ['employee', 'statut']

    def create(self, request, *args, **kwargs):
        # Interdire aux simples agents de creer une maladie
        role = getattr(request.user, 'role', '')
        if not request.user.is_superuser and role not in (
                'CHEF_UNITE', 'ADMIN', 'SUPERVISEUR'):
            from rest_framework.response import Response
            return Response(
                {'detail': "Reserve au chef d'unite / administrateur. "
                           "Un agent ne peut pas se declarer en maladie "
                           "lui-meme ; il doit fournir un certificat "
                           "medical a sa hierarchie."},
                status=403,
            )
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        # Le chef declare la maladie, on l'enregistre comme declarant
        maladie = serializer.save(declaree_par=self.request.user)
        # Notifier l'agent concerne
        try:
            from apps.notifications.models import Notification
            emp = maladie.employee
            user = getattr(emp, 'user', None)
            if user:
                Notification.objects.create(
                    user=user,
                    type_notification='MALADIE_DECLAREE',
                    titre='Une absence maladie a été enregistrée',
                    contenu=(
                        f'Une absence pour maladie a été déclarée pour vous du '
                        f'{maladie.date_debut.strftime("%d/%m/%Y")} '
                        f"par {self.request.user.nom_complet}."
                    ),
                    metadata={'maladie_id': maladie.id},
                )
        except Exception:
            pass


class RappelProactifIAViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RappelProactifIA.objects.select_related(
        'employee_concerne__user', 'destinataire',
    ).order_by('-created_at')
    serializer_class = RappelProactifIASerializer
    filterset_fields = ['destinataire', 'statut', 'type_rappel']

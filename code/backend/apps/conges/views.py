"""Vues REST pour les conges - inclut la detection de conflit d'effectif."""
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import LeaveType, LeaveBalance, LeaveRequest
from .serializers import (
    LeaveTypeSerializer,
    LeaveBalanceSerializer,
    LeaveRequestSerializer,
)


class LeaveTypeViewSet(viewsets.ModelViewSet):
    queryset = LeaveType.objects.all()
    serializer_class = LeaveTypeSerializer


class LeaveBalanceViewSet(viewsets.ModelViewSet):
    queryset = LeaveBalance.objects.select_related('employee', 'leave_type')
    serializer_class = LeaveBalanceSerializer
    filterset_fields = ['employee', 'leave_type', 'annee']


class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.select_related(
        'employee', 'leave_type', 'valide_par', 'remplacant',
    )
    serializer_class = LeaveRequestSerializer
    filterset_fields = ['employee', 'leave_type']

    # Mapping UPPER (frontend) -> lowercase (DB)
    STATUT_REVERSE_MAP = {
        'EN_ATTENTE_CHEF': 'en_attente',
        'EN_ATTENTE_RH': 'en_attente_rh',
        'PROPOSITION_COULISSEMENT': 'proposition_coulissement',
        'VALIDEE': 'validee',
        'REJETEE': 'refusee',
        'EN_CONGE': 'en_cours',
        'EN_COURS': 'en_cours',
        'TERMINEE': 'terminee',
        'ANNULEE': 'annulee',
    }

    def get_queryset(self):
        """Filtre custom : accepte statuts UPPER du frontend + restriction agent.

        Regle de securite :
          - Un agent (role != CHEF_UNITE) ne voit QUE ses propres conges.
          - Un chef d'unite voit tous les conges (ou ceux qu'il filtre).

        Le filtre tient compte du statut effectif (calcule dynamiquement
        selon les dates) pour EN_CONGE, TERMINEE et VALIDEE.
        """
        from datetime import date
        qs = super().get_queryset()

        # Restriction agent : chaque employe ne voit que ses conges
        user = self.request.user
        if user.is_authenticated and getattr(user, 'role', '') != 'CHEF_UNITE' \
                and not user.is_superuser:
            try:
                qs = qs.filter(employee=user.employee)
            except Exception:
                qs = qs.none()

        statut = self.request.query_params.get('statut')
        if not statut:
            return qs

        today = date.today()

        if statut == 'TERMINEE':
            return qs.filter(
                statut__in=['validee', 'en_cours', 'terminee'],
                date_fin__lt=today,
            )
        if statut == 'EN_CONGE':
            return qs.filter(
                statut__in=['validee', 'en_cours'],
                date_debut__lte=today,
                date_fin__gte=today,
            )
        if statut == 'VALIDEE':
            return qs.filter(statut='validee', date_debut__gt=today)

        statut_db = self.STATUT_REVERSE_MAP.get(statut, statut.lower())
        return qs.filter(statut=statut_db)

    def perform_create(self, serializer):
        """A la creation, on detecte tout conflit d'effectif (CU11).

        La detection de conflit est best-effort : si elle echoue (unite
        sans chef, notification KO, etc.), la demande de conge doit tout
        de meme etre enregistree. Sans ce guard, un IntegrityError dans
        detecter_conflits ferait renvoyer 500 alors que le conge a bien
        ete cree cote DB - ce qui bloquait l'app mobile.
        """
        from apps.coulissement.services import detecter_conflits
        leave_request = serializer.save()
        try:
            detecter_conflits(leave_request)
        except Exception:
            # On ne veut PAS casser la reponse 201 pour un souci de detection.
            pass

    @action(detail=True, methods=['post'])
    def valider(self, request, pk=None):
        """Validation d'un conge par le chef d'unite (CU04)."""
        leave_request = self.get_object()

        from apps.coulissement.services import detecter_conflits
        conflits = detecter_conflits(leave_request)

        if conflits.exists():
            return Response(
                {
                    'message': 'Conflit d effectif detecte',
                    'conflits': [c.id for c in conflits],
                    'suggestion': 'Utiliser /api/coulissement/proposer pour proposer un decalage',
                },
                status=status.HTTP_409_CONFLICT,
            )

        leave_request.statut = LeaveRequest.Statut.VALIDEE
        leave_request.valide_par = request.user
        leave_request.date_validation = timezone.now()
        leave_request.commentaire_chef = request.data.get('commentaire', '')
        leave_request.save()

        try:
            balance = LeaveBalance.objects.get(
                employee=leave_request.employee,
                leave_type=leave_request.leave_type,
                annee=leave_request.date_debut.year,
            )
            balance.solde_pris += leave_request.jours_decomptes
            balance.solde_restant -= leave_request.jours_decomptes
            balance.save()
        except LeaveBalance.DoesNotExist:
            pass

        # Notification a l'agent : conge valide
        try:
            from apps.notifications.models import Notification
            Notification.objects.create(
                user=leave_request.employee.user,
                type_notification='CONGE_VALIDE',
                titre='Votre congé a été validé',
                contenu=(
                    f'Votre demande de congé du '
                    f'{leave_request.date_debut.strftime("%d/%m/%Y")} au '
                    f'{leave_request.date_fin.strftime("%d/%m/%Y")} a été '
                    f'validée par {request.user.nom_complet}.'
                ),
                metadata={'leave_request_id': leave_request.id},
            )
        except Exception:
            pass

        return Response(self.get_serializer(leave_request).data)

    @action(detail=True, methods=['post'])
    def refuser(self, request, pk=None):
        """Refus d'un conge par le chef (CU04 alternatif)."""
        leave_request = self.get_object()
        leave_request.statut = LeaveRequest.Statut.REFUSEE
        leave_request.motif_refus = request.data.get('motif', '')
        leave_request.valide_par = request.user
        leave_request.save()

        # Notification a l'agent : conge refuse
        try:
            from apps.notifications.models import Notification
            Notification.objects.create(
                user=leave_request.employee.user,
                type_notification='CONGE_REFUSE',
                titre='Votre congé a été refusé',
                contenu=(
                    f'Votre demande de congé du '
                    f'{leave_request.date_debut.strftime("%d/%m/%Y")} au '
                    f'{leave_request.date_fin.strftime("%d/%m/%Y")} a été '
                    f'refusée par {request.user.nom_complet}. '
                    f'Motif : {leave_request.motif_refus or "non précisé"}.'
                ),
                metadata={'leave_request_id': leave_request.id},
            )
        except Exception:
            pass

        return Response(self.get_serializer(leave_request).data)

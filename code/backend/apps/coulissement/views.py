"""Vues REST pour le coulissement."""
from datetime import datetime
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.conges.models import LeaveRequest
from .models import ConflitEffectif, PropositionCoulissement
from .serializers import ConflitSerializer, PropositionSerializer
from .services import calculer_coulissements_possibles, detecter_conflits


def _statut_lower(value):
    return value.lower() if value else value


class ConflitViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ConflitEffectif.objects.select_related(
        'unite', 'chef_unite', 'proposition',
    )
    serializer_class = ConflitSerializer
    filterset_fields = ['unite']

    def get_queryset(self):
        qs = super().get_queryset()
        statut = self.request.query_params.get('statut')
        if statut:
            qs = qs.filter(statut=_statut_lower(statut))
        return qs


class PropositionViewSet(viewsets.ModelViewSet):
    queryset = PropositionCoulissement.objects.select_related(
        'leave_request', 'conflit', 'propose_par',
    )
    serializer_class = PropositionSerializer
    filterset_fields = ['leave_request']

    def get_queryset(self):
        qs = super().get_queryset()
        statut = self.request.query_params.get('statut')
        if statut:
            qs = qs.filter(statut=_statut_lower(statut))
        # Filtre agent : ?employee=X pour ne voir que SES propositions.
        employee = self.request.query_params.get('employee')
        if employee:
            qs = qs.filter(leave_request__employee_id=employee)
        # Restriction par role : un agent ne voit QUE ses propositions,
        # meme sans passer le parametre employee.
        user = self.request.user
        role = getattr(user, 'role', '')
        if role and role != 'CHEF_UNITE' and not user.is_superuser:
            try:
                qs = qs.filter(leave_request__employee=user.employee)
            except Exception:
                qs = qs.none()
        return qs

    @action(detail=True, methods=['post'])
    def accepter(self, request, pk=None):
        """L'employe accepte la proposition (CU13)."""
        proposition = self.get_object()

        if proposition.statut != PropositionCoulissement.Statut.EN_ATTENTE:
            return Response({'error': 'Proposition deja traitee'}, status=status.HTTP_400_BAD_REQUEST)

        # Mettre a jour la proposition
        proposition.statut = PropositionCoulissement.Statut.ACCEPTEE
        proposition.date_reponse = timezone.now()
        proposition.save()

        # Mettre a jour le conge
        leave = proposition.leave_request
        leave.date_debut = proposition.date_debut_proposee
        leave.date_fin = proposition.date_fin_proposee
        leave.statut = LeaveRequest.Statut.VALIDEE
        leave.save()

        # Resoudre le conflit
        conflit = proposition.conflit
        conflit.statut = ConflitEffectif.Statut.RESOLU_COULISSEMENT
        conflit.date_resolution = timezone.now()
        conflit.proposition = proposition
        conflit.save()

        return Response(self.get_serializer(proposition).data)

    @action(detail=True, methods=['post'])
    def refuser(self, request, pk=None):
        """L'employe refuse la proposition (CU13)."""
        proposition = self.get_object()
        proposition.statut = PropositionCoulissement.Statut.REFUSEE
        proposition.motif_refus = request.data.get('motif', '')
        proposition.date_reponse = timezone.now()
        proposition.save()

        # Le conge revient en attente chef
        leave = proposition.leave_request
        leave.statut = LeaveRequest.Statut.EN_ATTENTE
        leave.save()

        return Response(self.get_serializer(proposition).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def calculer_propositions(request):
    """
    Endpoint pour que le chef d'unite demande a l'IA des suggestions de coulissement.
    POST /api/coulissement/calculer/ {leave_request_id: 42}
    """
    leave_id = request.data.get('leave_request_id')
    leave = get_object_or_404(LeaveRequest, id=leave_id)
    propositions = calculer_coulissements_possibles(leave)
    return Response({'propositions': propositions})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def proposer_coulissement(request):
    """
    Le chef d'unite envoie une proposition a l'employe.
    POST /api/coulissement/proposer/
    {
        leave_request_id: 42,
        conflit_id: 1,
        date_debut_proposee: "2026-07-31",
        date_fin_proposee: "2026-08-02",
        message: "Conflit avec mission de M. KOM"
    }
    """
    leave = get_object_or_404(LeaveRequest, id=request.data['leave_request_id'])
    conflit = get_object_or_404(ConflitEffectif, id=request.data['conflit_id'])

    date_debut_proposee = datetime.strptime(
        request.data['date_debut_proposee'], '%Y-%m-%d'
    ).date()
    date_fin_proposee = datetime.strptime(
        request.data['date_fin_proposee'], '%Y-%m-%d'
    ).date()

    decalage = (date_debut_proposee - leave.date_debut).days

    proposition = PropositionCoulissement.objects.create(
        leave_request=leave,
        conflit=conflit,
        date_debut_initiale=leave.date_debut,
        date_fin_initiale=leave.date_fin,
        date_debut_proposee=date_debut_proposee,
        date_fin_proposee=date_fin_proposee,
        decalage_jours=decalage,
        propose_par=request.user,
        message_chef=request.data.get('message', ''),
        suggere_par_ia=request.data.get('suggere_par_ia', False),
    )

    # Mettre a jour le statut du conge
    leave.statut = LeaveRequest.Statut.PROPOSITION_COULISSEMENT
    leave.save()

    # Notifier l'employe
    from apps.notifications.models import Notification
    Notification.objects.create(
        user=leave.employee.user,
        type_notification='PROPOSITION_COULISSEMENT',
        titre='Proposition de coulissement de votre conge',
        contenu=(
            f"Votre chef d'unite propose de decaler votre conge du "
            f"{date_debut_proposee} au {date_fin_proposee}."
        ),
    )

    return Response(
        PropositionSerializer(proposition).data,
        status=status.HTTP_201_CREATED,
    )

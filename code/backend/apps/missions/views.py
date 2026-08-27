from datetime import date
from rest_framework import viewsets
from .models import Mission
from .serializers import MissionSerializer, STATUT_MAP


# Reverse map : UPPER (frontend) -> lower (DB)
STATUT_REVERSE_MAP = {v: k for k, v in STATUT_MAP.items()}


class MissionViewSet(viewsets.ModelViewSet):
    queryset = Mission.objects.select_related('employee', 'unite', 'demande_par')
    serializer_class = MissionSerializer
    filterset_fields = ['employee', 'unite']

    def _notify_agent(self, mission, action):
        """Cree une Notification a l'agent concerne par une mission."""
        try:
            from apps.notifications.models import Notification
            emp = mission.employee
            user = getattr(emp, 'user', None)
            if not user:
                return
            titres = {
                'create': 'Nouvelle mission assignée',
                'update': 'Votre mission a été modifiée',
                'delete': 'Mission annulée',
            }
            Notification.objects.create(
                user=user,
                type_notification=f'MISSION_{action.upper()}',
                titre=titres.get(action, 'Mission mise à jour'),
                contenu=(
                    f'{mission.motif or "Mission"} — '
                    f'{mission.date_debut.strftime("%d/%m/%Y")} au '
                    f'{mission.date_fin.strftime("%d/%m/%Y")}.'
                ),
                metadata={'mission_id': mission.id},
            )
        except Exception:
            pass

    def perform_create(self, serializer):
        mission = serializer.save()
        self._notify_agent(mission, 'create')

    def perform_update(self, serializer):
        mission = serializer.save()
        self._notify_agent(mission, 'update')

    def perform_destroy(self, instance):
        self._notify_agent(instance, 'delete')
        instance.delete()

    def get_queryset(self):
        qs = super().get_queryset()
        # Restriction agent : ne voit que ses missions ; chef voit tout
        user = self.request.user
        if user.is_authenticated and getattr(user, 'role', '') != 'CHEF_UNITE' \
                and not user.is_superuser:
            try:
                qs = qs.filter(employee=user.employee)
            except Exception:
                qs = qs.none()

        today = date.today()
        statut = self.request.query_params.get('statut')

        if statut == 'EN_COURS':
            # Mission validée OU en_cours dont les dates couvrent aujourd'hui
            qs = qs.filter(statut__in=['validee', 'en_cours'],
                           date_debut__lte=today, date_fin__gte=today)
        elif statut == 'VALIDEE':
            # Mission validée à venir (date_debut > today)
            qs = qs.filter(statut='validee', date_debut__gt=today)
        elif statut == 'TERMINEE':
            # Mission terminée OU validée dont la fin est dépassée
            qs = qs.filter(
                models_or_terminee_q(today)
            )
        elif statut and statut in STATUT_REVERSE_MAP:
            qs = qs.filter(statut=STATUT_REVERSE_MAP[statut])
        elif statut:
            qs = qs.filter(statut=statut.lower())
        return qs


def models_or_terminee_q(today):
    """Q object : mission terminée OU validée dont date_fin < today."""
    from django.db.models import Q
    return Q(statut='terminee') | Q(statut='validee', date_fin__lt=today) | Q(statut='en_cours', date_fin__lt=today)

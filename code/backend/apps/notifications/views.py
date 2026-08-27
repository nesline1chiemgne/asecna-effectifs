from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    filterset_fields = ['lue', 'type_notification', 'is_favorite']

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def marquer_lue(self, request, pk=None):
        notif = self.get_object()
        notif.lue = True
        notif.date_lecture = timezone.now()
        notif.save()
        return Response(self.get_serializer(notif).data)

    @action(detail=True, methods=['post'])
    def toggle_favori(self, request, pk=None):
        notif = self.get_object()
        notif.is_favorite = not notif.is_favorite
        notif.save()
        return Response(self.get_serializer(notif).data)

    @action(detail=False, methods=['post'])
    def marquer_toutes_lues(self, request):
        n = Notification.objects.filter(user=request.user, lue=False).update(
            lue=True, date_lecture=timezone.now(),
        )
        return Response({'marquees': n})

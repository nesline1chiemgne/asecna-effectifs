from datetime import date, timedelta
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Skill, EmployeeSkill
from .serializers import SkillSerializer, EmployeeSkillSerializer


class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class EmployeeSkillViewSet(viewsets.ModelViewSet):
    queryset = EmployeeSkill.objects.select_related('employee__user', 'skill').order_by('employee__matricule', 'skill__code')
    serializer_class = EmployeeSkillSerializer
    filterset_fields = ['employee', 'skill']

    def get_queryset(self):
        """Restriction agent : ne voit que SES certifications.
        Le chef d'unite voit tous les agents.
        """
        qs = super().get_queryset()
        user = self.request.user
        if user.is_authenticated and getattr(user, 'role', '') != 'CHEF_UNITE' \
                and not user.is_superuser:
            try:
                qs = qs.filter(employee=user.employee)
            except Exception:
                qs = qs.none()
        return qs

    @action(detail=False, methods=['get'])
    def expirantes(self, request):
        """Compétences expirantes dans les N prochains jours (défaut 90).

        Filtres facultatifs :
          - ?employee=X : agent (mobile - ne voit que ses certifs)
          - ?unite_id=X : unite (chef - filtre par affectation)
          - ?jours=N   : horizon en jours (defaut 90)
        """
        jours = int(request.query_params.get('jours', 90))
        unite_id = request.query_params.get('unite_id')
        employee_id = request.query_params.get('employee')
        seuil = date.today() + timedelta(days=jours)

        qs = self.get_queryset().filter(
            date_expiration__isnull=False,
            date_expiration__lte=seuil,
        )
        if employee_id:
            qs = qs.filter(employee_id=employee_id)
        if unite_id:
            qs = qs.filter(employee__unite_id=unite_id)

        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=['get'])
    def par_agent(self, request):
        """Compétences groupées par agent."""
        all_certifs = self.get_queryset()
        groupes = {}
        for c in all_certifs:
            mat = c.employee.matricule
            if mat not in groupes:
                groupes[mat] = {
                    'matricule': mat,
                    'nom_complet': c.employee.user.nom_complet,
                    'role': getattr(c.employee.user, 'role_display', ''),
                    'certifications': [],
                }
            data = self.get_serializer(c).data
            groupes[mat]['certifications'].append(data)
        return Response(list(groupes.values()))

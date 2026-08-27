from rest_framework import viewsets
from .models import CategoriePro, Employee
from .serializers import CategorieProSerializer, EmployeeSerializer


class CategorieProViewSet(viewsets.ModelViewSet):
    queryset = CategoriePro.objects.all()
    serializer_class = CategorieProSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.filter(is_active=True).select_related(
        'user', 'unite', 'categorie',
    ).order_by('matricule')  # tri par matricule
    serializer_class = EmployeeSerializer
    filterset_fields = ['unite', 'categorie']
    search_fields = ['matricule', 'user__nom', 'user__prenom']

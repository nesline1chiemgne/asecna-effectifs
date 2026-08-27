from django.db import models


class Skill(models.Model):
    code = models.CharField(max_length=20, unique=True)
    libelle = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    duree_validite_mois = models.PositiveSmallIntegerField(null=True, blank=True)
    obligatoire_pour_atc = models.BooleanField(default=False)

    class Meta:
        db_table = 'skills_catalog'


class EmployeeSkill(models.Model):
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='skills',
    )
    skill = models.ForeignKey(Skill, on_delete=models.PROTECT)
    date_obtention = models.DateField()
    date_expiration = models.DateField(null=True, blank=True)
    niveau = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'employee_skills'
        unique_together = (('employee', 'skill'),)

from django.urls import path
from . import views

urlpatterns = [
    path('me/semaine/', views.mes_heures_semaine, name='heures-me-semaine'),
    path('me/mois/', views.mes_heures_mois, name='heures-me-mois'),
    path('agent/<int:agent_id>/semaine/', views.heures_agent,
         name='heures-agent-semaine'),
    path('agent/<int:agent_id>/semaine/reset/', views.heures_agent_reset,
         name='heures-agent-semaine-reset'),
    path('resume/', views.resume_heures_agents, name='heures-resume'),
    path('analytics/charge/', views.analytics_charge,
         name='heures-analytics-charge'),
    path('analytics/effectifs/', views.analytics_effectifs,
         name='heures-analytics-effectifs'),
    path('analytics/conges/', views.analytics_conges,
         name='heures-analytics-conges'),
    path('analytics/competences/', views.analytics_competences,
         name='heures-analytics-competences'),
    path('analytics/rapport-hebdo/', views.analytics_weekly_report,
         name='heures-analytics-rapport-hebdo'),
]

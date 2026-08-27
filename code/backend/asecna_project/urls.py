"""URL config pour le progiciel ASECNA Effectifs."""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    # Administration Django (utile pour la demo)
    path('admin/', admin.site.urls),

    # Authentification JWT
    path('api/auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/', include('apps.authentication.urls')),

    # API metier
    path('api/organisation/', include('apps.organisation.urls')),
    path('api/employees/', include('apps.employees.urls')),
    path('api/conges/', include('apps.conges.urls')),
    path('api/missions/', include('apps.missions.urls')),
    path('api/competences/', include('apps.competences.urls')),
    path('api/coulissement/', include('apps.coulissement.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/chatbot/', include('apps.chatbot.urls')),
    path('api/horaires/', include('apps.horaires.urls')),
    path('api/heures/', include('apps.heures.urls')),

    # Documentation API (Swagger + Redoc)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

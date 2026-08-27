"""URLs pour l'authentification."""
from django.urls import path
from .views import MeView, LogoutView, RegisterView, ForgotPasswordView

urlpatterns = [
    path('me/', MeView.as_view(), name='auth-me'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('register/', RegisterView.as_view(), name='auth-register'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='auth-forgot'),
]

"""URLs du chatbot a menu guide."""
from django.urls import path

from .views import ask, questions_list

urlpatterns = [
    path('questions/', questions_list, name='chatbot-questions'),
    path('ask/', ask, name='chatbot-ask'),
]

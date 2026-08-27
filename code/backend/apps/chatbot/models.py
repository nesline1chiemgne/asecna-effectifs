"""Modeles pour l'assistant Tour de Controle (chatbot a menu guide).

Depuis la V2 (juillet 2026), l'assistant est un chatbot deterministe a
menu guide : 15 questions predefinies groupees en 6 categories, chacune
associee a un handler Python (voir handlers.py). Les modeles
ChatConversation / ChatMessage sont conserves pour l'historique et
l'audit.
"""
from django.conf import settings
from django.db import models


class PredefinedQuestion(models.Model):
    """Question predefinie du chatbot a menu guide."""

    class Categorie(models.TextChoices):
        EFFECTIFS = 'Effectifs', 'Effectifs'
        CONGES = 'Conges', 'Conges'
        MISSIONS = 'Missions', 'Missions'
        ALERTES = 'Alertes', 'Alertes'
        COMPETENCES = 'Competences', 'Competences'
        PLANNING = 'Planning', 'Planning'

    code = models.CharField(max_length=40, unique=True)
    categorie = models.CharField(max_length=20, choices=Categorie.choices)
    question = models.CharField(max_length=255)
    ordre = models.PositiveSmallIntegerField(default=0)
    icone = models.CharField(max_length=40, blank=True, help_text='Nom icone Lucide (frontend)')
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'chatbot_predefined_questions'
        verbose_name = 'Question predefinie'
        verbose_name_plural = 'Questions predefinies'
        ordering = ['categorie', 'ordre']

    def __str__(self):
        return f"[{self.categorie}] {self.code}"


class ChatConversation(models.Model):
    """Une conversation entre un utilisateur et l'assistant (historique)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_conversations',
    )
    titre = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'chat_conversations'
        ordering = ['-updated_at']

    def __str__(self):
        try:
            return f"Conversation {self.id} - {self.user.nom_complet}"
        except Exception:
            return f"Conversation {self.id}"


class ChatMessage(models.Model):
    """Un message dans une conversation (question posee + reponse renvoyee)."""

    class Role(models.TextChoices):
        USER = 'user', 'Utilisateur'
        ASSISTANT = 'assistant', 'Assistant'
        SYSTEM = 'system', 'Systeme'

    conversation = models.ForeignKey(
        ChatConversation,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField()
    question_code = models.CharField(max_length=40, blank=True, help_text='Code de la question predefinie')
    function_call = models.JSONField(null=True, blank=True)
    tokens_used = models.PositiveIntegerField(null=True, blank=True)
    duree_ms = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chat_messages'
        ordering = ['created_at']

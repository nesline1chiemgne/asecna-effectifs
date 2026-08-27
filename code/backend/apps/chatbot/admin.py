from django.contrib import admin

from .models import ChatConversation, ChatMessage, PredefinedQuestion


class MessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ('role', 'content', 'question_code', 'created_at')


@admin.register(ChatConversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'titre', 'created_at')
    list_filter = ('user',)
    inlines = [MessageInline]


@admin.register(PredefinedQuestion)
class PredefinedQuestionAdmin(admin.ModelAdmin):
    list_display = ('code', 'categorie', 'question', 'ordre', 'is_active')
    list_filter = ('categorie', 'is_active')
    search_fields = ('code', 'question')
    ordering = ('categorie', 'ordre')

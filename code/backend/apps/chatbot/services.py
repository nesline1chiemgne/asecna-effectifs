"""Compatibilite retro : ce module a ete vide en juillet 2026.

L'ancien service Groq/Llama a ete retire au profit d'un chatbot
deterministe a menu guide. La logique metier est desormais implementee
dans handlers.py, exposee par views.py.

Ce fichier est conserve pour eviter des ImportError dans d'anciens tests
ou scripts. Toute nouvelle fonctionnalite doit aller dans handlers.py.
"""

# Pas de re-export : les anciens noms (chat_with_assistant, etc.) ne
# sont plus disponibles. Migrez vers apps.chatbot.handlers.execute().

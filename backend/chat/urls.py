from django.urls import path
from .views import send_message, conversation_history

urlpatterns = [
    path('', send_message, name='send-message'),
    path('<int:conversation_id>/', conversation_history, name='conversation-history'),
]

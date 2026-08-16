from django.urls import path
from .views import voice_settings_view

urlpatterns = [
    path('', voice_settings_view, name='voice-settings'),
]

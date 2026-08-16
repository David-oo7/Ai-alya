from django.db import models
from users.models import UserProfile


class VoiceSettings(models.Model):
    user = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name='voice_settings')
    voice_gender = models.CharField(max_length=10, default='female')
    language = models.CharField(max_length=10, default='uz')
    speed = models.FloatField(default=1.0)
    tts_enabled = models.BooleanField(default=True)
    stt_enabled = models.BooleanField(default=True)

    def __str__(self):
        return f"VoiceSettings({self.user})"

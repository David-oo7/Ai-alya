from django.db import models
from users.models import UserProfile


class AIModelConfig(models.Model):
    """AI provider/model konfiguratsiyasi (adapter arxitekturasi)."""
    PROVIDER_CHOICES = [
        ('gemini', 'Gemini'),
        ('openrouter', 'OpenRouter'),
    ]
    name = models.CharField(max_length=100, unique=True)
    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES, default='gemini')
    model_id = models.CharField(max_length=100, default='gemini-1.5-flash')
    system_prompt = models.TextField(
        default=(
            "Sen ayol AI yordamchisan. Foydalanuvchi bilan o'zbek tilida, "
            "muloyim, tabiiy va qisqa jumlalar bilan gaplashasan. Har bir "
            "javobingda mos emotsiyani ('happy','neutral','thinking','sad',"
            "'surprised','excited','worried','confused','angry') tanlaysan."
        )
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class AvatarSettings(models.Model):
    """Foydalanuvchiga tegishli avatar va animatsiya sozlamalari."""
    user = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name='avatar_settings')
    animation_enabled = models.BooleanField(default=True)
    lip_sync_enabled = models.BooleanField(default=True)
    avatar_model = models.CharField(max_length=255, default='default_female')

    def __str__(self):
        return f"AvatarSettings({self.user})"

from django.db import models
from users.models import UserProfile


class Memory(models.Model):
    """Uzoq muddatli xotirada saqlanadigan muhim faktlar."""
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='memories')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content[:50]

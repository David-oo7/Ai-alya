from django.db import models
from users.models import UserProfile


class Conversation(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255, blank=True, default='Suhbat')

    def __str__(self):
        return f"{self.user} - {self.title}"


class Message(models.Model):
    ROLE_CHOICES = [('user', 'User'), ('assistant', 'Assistant')]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    emotion = models.CharField(max_length=20, blank=True, default='neutral')
    animation = models.CharField(max_length=20, blank=True, default='idle')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role}] {self.content[:40]}"

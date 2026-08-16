from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response

from users.models import UserProfile
from .models import AvatarSettings, AIModelConfig


def index_view(request):
    """Telegram Mini App uchun asosiy HTML sahifa."""
    return render(request, 'assistant/index.html')


@api_view(['GET', 'POST'])
def settings_view(request):
    telegram_id = request.data.get('telegram_id') or request.query_params.get('telegram_id')
    if not telegram_id:
        return Response({'detail': 'telegram_id kerak.'}, status=400)

    profile, _ = UserProfile.objects.get_or_create(telegram_id=telegram_id)
    avatar_settings, _ = AvatarSettings.objects.get_or_create(user=profile)

    if request.method == 'POST':
        for field in ('animation_enabled', 'lip_sync_enabled', 'avatar_model'):
            if field in request.data:
                setattr(avatar_settings, field, request.data[field])
        avatar_settings.save()

    return Response({
        'animation_enabled': avatar_settings.animation_enabled,
        'lip_sync_enabled': avatar_settings.lip_sync_enabled,
        'avatar_model': avatar_settings.avatar_model,
        'available_models': list(AIModelConfig.objects.filter(is_active=True).values_list('name', flat=True)),
    })

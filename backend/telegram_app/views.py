import json

from rest_framework.decorators import api_view
from rest_framework.response import Response

from users.models import UserProfile
from .auth import verify_init_data


@api_view(['POST'])
def telegram_login(request):
    """Telegram Mini App dan kelgan initData ni tekshirib, UserProfile yaratadi/yangilaydi."""
    init_data = request.data.get('init_data', '')
    parsed = verify_init_data(init_data)

    if parsed is None:
        return Response({'detail': 'Telegram autentifikatsiya muvaffaqiyatsiz.'}, status=401)

    user_json = parsed.get('user')
    if not user_json:
        return Response({'detail': "Foydalanuvchi ma'lumoti topilmadi."}, status=400)

    try:
        user_data = json.loads(user_json)
    except (json.JSONDecodeError, TypeError):
        return Response({'detail': "user maydonini o'qib bo'lmadi."}, status=400)

    profile, _ = UserProfile.objects.update_or_create(
        telegram_id=user_data.get('id'),
        defaults={
            'username': user_data.get('username', ''),
            'first_name': user_data.get('first_name', ''),
            'last_name': user_data.get('last_name', ''),
            'language_code': user_data.get('language_code', 'uz'),
        },
    )

    return Response({
        'user_id': profile.id,
        'telegram_id': profile.telegram_id,
        'username': profile.username,
        'first_name': profile.first_name,
    })

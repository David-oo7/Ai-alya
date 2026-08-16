"""
Voice sozlamalari API.

MUHIM: STT/TTS ning o'zi backendda emas, brauzerning Web Speech API
(SpeechRecognition / speechSynthesis) orqali frontendda amalga oshiriladi —
shu bilan tashqi STT/TTS provider va API kalitlarisiz ishlaydi.
Agar kelajakda alohida STT/TTS provider (masalan Google Cloud, ElevenLabs)
ulanmoqchi bo'lsangiz, shu joyga proxy endpoint qo'shiladi.
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response

from users.models import UserProfile
from .models import VoiceSettings


@api_view(['GET', 'POST'])
def voice_settings_view(request):
    telegram_id = request.data.get('telegram_id') or request.query_params.get('telegram_id')
    if not telegram_id:
        return Response({'detail': 'telegram_id kerak.'}, status=400)

    profile, _ = UserProfile.objects.get_or_create(telegram_id=telegram_id)
    settings_obj, _ = VoiceSettings.objects.get_or_create(user=profile)

    if request.method == 'POST':
        for field in ('voice_gender', 'language', 'speed', 'tts_enabled', 'stt_enabled'):
            if field in request.data:
                setattr(settings_obj, field, request.data[field])
        settings_obj.save()

    return Response({
        'voice_gender': settings_obj.voice_gender,
        'language': settings_obj.language,
        'speed': settings_obj.speed,
        'tts_enabled': settings_obj.tts_enabled,
        'stt_enabled': settings_obj.stt_enabled,
    })

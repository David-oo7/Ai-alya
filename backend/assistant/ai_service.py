"""
AI adapter servisi — bir nechta provider (Gemini, OpenRouter, OmniRoute)
orasida AVTOMATIK ALMASHINADIGAN (failover) tizim.

Ishlash tartibi:
  settings.AI_PROVIDER_ORDER (masalan "gemini,openrouter,omniroute")
  bo'yicha providerlar ketma-ket sinab ko'riladi. Agar birinchisi limit
  tugashi (429), tarmoq xatosi yoki boshqa muammo bilan javob bermasa,
  AVTOMATIK ravishda ro'yxatdagi keyingi providerga o'tiladi. API kaliti
  sozlanmagan provider avtomatik o'tkazib yuboriladi (so'rov yubormaydi).

Umumiy interfeys: AIService.get_response(message, history) ->
    {"text": str, "emotion": str, "animation": str, "voice": bool,
     "provider_used": str | None}

Yangi provider qo'shish uchun BaseAIProvider'dan meros oluvchi klass
yozib, PROVIDER_CLASSES dictga qo'shish kifoya.
"""
import json
import logging
import re

import requests
from django.conf import settings

logger = logging.getLogger('assistant.ai_service')

VALID_EMOTIONS = {
    'happy', 'neutral', 'thinking', 'sad', 'surprised',
    'excited', 'worried', 'confused', 'angry',
}

DEFAULT_SYSTEM_PROMPT = (
    "Sen ayol AI yordamchisan. Foydalanuvchi bilan o'zbek tilida, "
    "muloyim, tabiiy va qisqa jumlalar bilan gaplashasan."
)


class ProviderError(Exception):
    """Provider so'rovni bajara olmadi (limit tugashi, tarmoq xatosi va
    h.k.) — bu holatda AIService avtomatik keyingi providerga o'tadi."""


def _history_to_messages(history: list) -> list:
    """Umumiy {'role','content'} tarixni OpenAI-uslubidagi messages
    formatiga o'giradi (Gemini uchun alohida moslashtiriladi)."""
    messages = []
    for h in history[-10:]:
        role = 'user' if h['role'] == 'user' else 'assistant'
        messages.append({'role': role, 'content': h['content']})
    return messages


class BaseAIProvider:
    name = 'base'

    def is_configured(self) -> bool:
        raise NotImplementedError

    def generate(self, system_prompt: str, message: str, history: list) -> str:
        """Muvaffaqiyatli bo'lsa matn qaytaradi, aks holda ProviderError
        ko'taradi (AIService buni ushlab, keyingi providerga o'tadi)."""
        raise NotImplementedError


class GeminiProvider(BaseAIProvider):
    name = 'gemini'

    def is_configured(self) -> bool:
        return bool(settings.GEMINI_API_KEY)

    def generate(self, system_prompt: str, message: str, history: list) -> str:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
        )

        contents = []
        for h in history[-10:]:
            role = 'user' if h['role'] == 'user' else 'model'
            contents.append({'role': role, 'parts': [{'text': h['content']}]})
        contents.append({'role': 'user', 'parts': [{'text': message}]})

        payload = {
            'system_instruction': {'parts': [{'text': system_prompt}]},
            'contents': contents,
        }

        try:
            resp = requests.post(url, json=payload, timeout=30)
        except requests.RequestException as e:
            raise ProviderError(f"gemini: tarmoq xatosi ({e})") from e

        if resp.status_code == 429:
            raise ProviderError("gemini: limit tugadi (429)")
        if not resp.ok:
            raise ProviderError(f"gemini: xatolik ({resp.status_code})")

        try:
            data = resp.json()
            return data['candidates'][0]['content']['parts'][0]['text']
        except (KeyError, IndexError, ValueError) as e:
            raise ProviderError(f"gemini: javobni o'qib bo'lmadi ({e})") from e


class OpenAICompatibleProvider(BaseAIProvider):
    """OpenAI-uslubidagi /chat/completions endpointiga ega har qanday
    provider uchun umumiy asos (OpenRouter, OmniRoute va h.k.)."""

    base_url = ''
    api_key = ''
    model = ''
    extra_headers = None

    def is_configured(self) -> bool:
        return bool(self.base_url)

    def generate(self, system_prompt: str, message: str, history: list) -> str:
        url = f"{self.base_url.rstrip('/')}/chat/completions"

        messages = [{'role': 'system', 'content': system_prompt}]
        messages.extend(_history_to_messages(history))
        messages.append({'role': 'user', 'content': message})

        headers = {'Content-Type': 'application/json'}
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        if self.extra_headers:
            headers.update(self.extra_headers)

        payload = {'model': self.model, 'messages': messages}

        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=30)
        except requests.RequestException as e:
            raise ProviderError(f"{self.name}: tarmoq xatosi ({e})") from e

        if resp.status_code == 429:
            raise ProviderError(f"{self.name}: limit tugadi (429)")
        if not resp.ok:
            raise ProviderError(f"{self.name}: xatolik ({resp.status_code})")

        try:
            data = resp.json()
            return data['choices'][0]['message']['content']
        except (KeyError, IndexError, ValueError) as e:
            raise ProviderError(f"{self.name}: javobni o'qib bo'lmadi ({e})") from e


class OpenRouterProvider(OpenAICompatibleProvider):
    name = 'openrouter'

    def is_configured(self) -> bool:
        return bool(settings.OPENROUTER_API_KEY)

    @property
    def base_url(self):
        return 'https://openrouter.ai/api/v1'

    @property
    def api_key(self):
        return settings.OPENROUTER_API_KEY

    @property
    def model(self):
        return settings.OPENROUTER_MODEL


class OmniRouteProvider(OpenAICompatibleProvider):
    """OmniRoute — 160+ AI provayderni bitta OpenAI-uslubidagi endpoint
    orqali birlashtiruvchi gateway (https://github.com/diegosouzapw/OmniRoute).
    Odatda lokalda (http://localhost:20128/v1) yoki o'zingiz deploy qilgan
    manzilda ishlaydi."""

    name = 'omniroute'

    def is_configured(self) -> bool:
        return bool(settings.OMNIROUTE_BASE_URL)

    @property
    def base_url(self):
        return settings.OMNIROUTE_BASE_URL

    @property
    def api_key(self):
        return settings.OMNIROUTE_API_KEY

    @property
    def model(self):
        return settings.OMNIROUTE_MODEL


PROVIDER_CLASSES = {
    'gemini': GeminiProvider(),
    'openrouter': OpenRouterProvider(),
    'omniroute': OmniRouteProvider(),
}


def _guess_emotion(text: str) -> str:
    lowered = text.lower()
    if any(w in lowered for w in ['ajoyib', "zo'r", 'rahmat', ':)', '😊']):
        return 'happy'
    if '?' in text:
        return 'thinking'
    if any(w in lowered for w in ['kechirasiz', 'uzr', 'afsus']):
        return 'sad'
    if any(w in lowered for w in ['vao', 'ajablanarli', '!']):
        return 'surprised'
    return 'neutral'


class AIService:
    def __init__(self, config=None):
        self.config = config

    def _get_provider_order(self) -> list:
        return [p.strip() for p in settings.AI_PROVIDER_ORDER.split(',') if p.strip()]

    def get_response(self, message: str, history: list) -> dict:
        from .models import AIModelConfig

        config = self.config
        if config is None:
            config = AIModelConfig.objects.filter(is_active=True).first()
        system_prompt = config.system_prompt if config else DEFAULT_SYSTEM_PROMPT

        order = self._get_provider_order()
        tried = []
        raw_text = None
        provider_used = None

        for provider_name in order:
            provider = PROVIDER_CLASSES.get(provider_name)
            if provider is None:
                logger.warning("Noma'lum AI provider nomi: %s", provider_name)
                continue
            if not provider.is_configured():
                # Kalit/URL sozlanmagan — jim o'tkazib yuboriladi, so'rov yubormaydi.
                continue

            try:
                raw_text = provider.generate(system_prompt, message, history)
                provider_used = provider_name
                break
            except ProviderError as e:
                tried.append(str(e))
                logger.warning("AI provider muvaffaqiyatsiz, keyingisiga o'tilmoqda: %s", e)
                continue

        if raw_text is None:
            if tried:
                logger.error("Barcha AI providerlar muvaffaqiyatsiz bo'ldi: %s", '; '.join(tried))
                text = (
                    "Kechirasiz, hozir barcha AI xizmatlariga ulanib bo'lmadi "
                    "(limit tugagan yoki tarmoq xatosi). Birozdan so'ng qayta "
                    "urinib ko'ring."
                )
            else:
                text = (
                    "Salom! Hozircha birorta ham AI provider kaliti (.env) "
                    "sozlanmagan, shuning uchun namunaviy javob beryapman: "
                    f"\"{message}\" haqida yozdingiz."
                )
            return {
                'text': text,
                'emotion': 'sad' if tried else 'neutral',
                'animation': 'talking',
                'voice': True,
                'provider_used': None,
            }

        # Ba'zi providerlar JSON qaytarishi mumkin — urinib ko'ramiz,
        # bo'lmasa oddiy matn + heuristik emotion ishlatamiz.
        try:
            parsed = json.loads(re.sub(r'^```json|```$', '', raw_text.strip()))
            text = parsed.get('text', raw_text)
            emotion = parsed.get('emotion', 'neutral')
        except (json.JSONDecodeError, AttributeError):
            text = raw_text
            emotion = _guess_emotion(raw_text)

        if emotion not in VALID_EMOTIONS:
            emotion = 'neutral'

        animation = 'talking' if emotion != 'thinking' else 'thinking'

        return {
            'text': text,
            'emotion': emotion,
            'animation': animation,
            'voice': True,
            'provider_used': provider_used,
        }

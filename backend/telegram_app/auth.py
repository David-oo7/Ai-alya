"""Telegram Mini App initData ni tekshirish (HMAC-SHA256).
Rasmiy hujjat: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""
import hashlib
import hmac
from urllib.parse import parse_qsl

from django.conf import settings


def verify_init_data(init_data: str) -> dict | None:
    """initData satrini tekshiradi. To'g'ri bo'lsa parslangan dict qaytaradi, aks holda None."""
    if not init_data:
        return None

    bot_token = settings.TELEGRAM_BOT_TOKEN
    if not bot_token:
        # Token sozlanmagan bo'lsa (masalan lokal test), tekshiruvni o'tkazib yuboramiz.
        return dict(parse_qsl(init_data))

    parsed = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = parsed.pop('hash', None)
    if not received_hash:
        return None

    data_check_string = '\n'.join(
        f'{k}={v}' for k, v in sorted(parsed.items())
    )
    secret_key = hmac.new(b'WebAppData', bot_token.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        return None

    return parsed

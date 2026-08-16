import os
import sys
import threading

from django.apps import AppConfig


class TelegramAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'telegram_app'

    def ready(self):
        # `manage.py migrate`, `makemigrations`, `shell` va h.k. buyruqlarda
        # botni ishga tushirmaymiz — faqat webserver (runserver) ishga
        # tushganda kerak.
        if 'runserver' not in sys.argv:
            return

        # Django autoreloader runserver'ni ikki marta ishga tushiradi:
        # birinchisi kuzatuvchi (watcher) jarayon, ikkinchisi haqiqiy server.
        # RUN_MAIN faqat haqiqiy server jarayonida 'true' bo'ladi.
        # --noreload bilan ishga tushirilsa, RUN_MAIN umuman o'rnatilmaydi.
        is_real_process = os.environ.get('RUN_MAIN') == 'true' or '--noreload' in sys.argv
        if not is_real_process:
            return

        from django.conf import settings
        if not settings.AUTOSTART_BOT:
            return

        from .bot import run_bot_in_thread

        thread = threading.Thread(target=run_bot_in_thread, daemon=True, name='telegram-bot')
        thread.start()

import asyncio

from django.core.management.base import BaseCommand

from telegram_app.bot import _start_polling


class Command(BaseCommand):
    help = "Telegram botni ishga tushiradi (webserversiz, alohida)."

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Telegram bot ishga tushmoqda...'))
        asyncio.run(_start_polling())

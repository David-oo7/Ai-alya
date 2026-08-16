"""
Telegram bot (aiogram 3.x), Django sozlamalaridan (settings.py) token va
MINIAPP_URL ni oladi. Bu fayl ikki xil rejimda ishlatiladi:

1) Avtomatik: `python manage.py runserver` ishga tushganda
   `telegram_app/apps.py` shu moduldagi `run_bot_in_thread()` ni
   background thread'da chaqiradi (AUTOSTART_BOT=True bo'lsa).
2) Qo'lda: `python manage.py runbot` — faqat botni (webserversiz)
   ishga tushirish uchun.
"""
import asyncio
import logging

from django.conf import settings

logger = logging.getLogger('telegram_app.bot')

_bot_started = False  # bir nechta marta ishga tushib ketmasligi uchun (masalan autoreload)


def _build_dispatcher():
    from aiogram import Router, F
    from aiogram.filters import CommandStart
    from aiogram.types import (
        Message,
        InlineKeyboardMarkup,
        InlineKeyboardButton,
        WebAppInfo,
        ReplyKeyboardMarkup,
        KeyboardButton,
    )
    from aiogram import Dispatcher

    router = Router()

    def ai_assistant_inline_keyboard() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🤖 AI Assistant', web_app=WebAppInfo(url=settings.MINIAPP_URL))],
        ])

    def main_reply_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text='🤖 AI Assistant', web_app=WebAppInfo(url=settings.MINIAPP_URL))],
                [KeyboardButton(text='💬 Chat'), KeyboardButton(text='🎙 Voice')],
                [KeyboardButton(text='⚙️ Settings')],
            ],
            resize_keyboard=True,
        )

    @router.message(CommandStart())
    async def cmd_start(message: Message):
        await message.answer(
            "Salom! 👋 Men sizning Telegram botingizman.\n\n"
            "Endi menda 3D AI Assistant ham bor — pastdagi tugmani bosing va "
            "u bilan yozma yoki ovozli suhbatlashing.",
            reply_markup=main_reply_keyboard(),
        )
        await message.answer(
            "AI Assistantni ochish uchun bosing:",
            reply_markup=ai_assistant_inline_keyboard(),
        )

    @router.message(F.text == '🤖 AI Assistant')
    async def open_assistant(message: Message):
        await message.answer(
            "AI Assistantni ochish uchun tugmani bosing:",
            reply_markup=ai_assistant_inline_keyboard(),
        )

    @router.message(F.text == '⚙️ Settings')
    async def settings_hint(message: Message):
        await message.answer(
            "Sozlamalar AI Assistant Mini App ichida (⚙️ tugma) joylashgan."
        )

    dp = Dispatcher()
    dp.include_router(router)
    return dp


async def _start_polling():
    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode

    if not settings.TELEGRAM_BOT_TOKEN:
        logger.warning(
            "TELEGRAM_BOT_TOKEN sozlanmagan (.env) — Telegram bot ishga "
            "tushmadi. Faqat Mini App (web) ishlayveradi."
        )
        return

    bot = Bot(
        token=settings.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = _build_dispatcher()

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Telegram bot polling boshlandi.")
        await dp.start_polling(bot)
    except Exception:
        logger.exception("Telegram bot ishga tushirishda xatolik yuz berdi.")
    finally:
        await bot.session.close()


def run_bot_in_thread():
    """Alohida thread ichida chaqiriladi — o'z asyncio event loop'ini yaratadi."""
    global _bot_started
    if _bot_started:
        return
    _bot_started = True
    try:
        asyncio.run(_start_polling())
    except Exception:
        logger.exception("Bot thread kutilmagan xatolik bilan to'xtadi.")

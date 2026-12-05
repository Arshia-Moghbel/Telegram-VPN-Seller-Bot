"""Language preference and small shared localization helpers."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import select

from database.models import User
from db import async_session

SUPPORTED_LANGUAGES = {"fa", "en"}


def language_keyboard(current_language: str | None = None) -> InlineKeyboardMarkup:
    """Offer a language switch every time /start is used."""
    fa_suffix = " ✅" if current_language == "fa" else ""
    en_suffix = " ✅" if current_language == "en" else ""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"🇮🇷 فارسی{fa_suffix}", callback_data="language_fa")],
            [InlineKeyboardButton(text=f"🇬🇧 English{en_suffix}", callback_data="language_en")],
        ]
    )


async def get_user_language(telegram_id: int) -> str:
    async with async_session() as session:
        language = await session.scalar(
            select(User.language).where(User.telegram_id == telegram_id)
        )
    return language if language in SUPPORTED_LANGUAGES else "fa"


async def set_user_language(telegram_id: int, language: str) -> bool:
    if language not in SUPPORTED_LANGUAGES:
        return False
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            return False
        user.language = language
        await session.commit()
    return True

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message, User as TelegramUser
from sqlalchemy import select

from database.models import User
from db import async_session
from keyboards.user import main_menu
from services.admin_service import get_content_settings, get_public_option_states, get_ui_labels
from services.content_service import render_content
from services.localization import get_user_language, language_keyboard, set_user_language

router = Router()


def welcome_heading(user: TelegramUser, language: str) -> str:
    """Use Telegram's account name; never ask the user to type it again."""
    name = user.full_name.strip() or user.username or ""
    if language == "en":
        return f"Hello {name} 👋\n\n" if name else "Hello 👋\n\n"
    return f"سلام {name}، خوش آمدید 👋\n\n" if name else "سلام، خوش آمدید 👋\n\n"


async def send_welcome(message: Message, user: TelegramUser, language: str) -> None:
    content = await get_content_settings(language)
    await message.answer(
        welcome_heading(user, language) + render_content(content["content_welcome"], name=user.full_name),
        reply_markup=main_menu(await get_ui_labels(language), await get_public_option_states()),
    )


@router.message(CommandStart())
async def start(message: Message) -> None:
    language: str | None = None
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.telegram_id == message.from_user.id))
        if user is None:
            session.add(User(telegram_id=message.from_user.id, username=message.from_user.username))
            await session.commit()
        else:
            user.username = message.from_user.username
            await session.commit()
            if user.is_blocked:
                content = await get_content_settings(await get_user_language(message.from_user.id))
                await message.answer(content["content_blocked"])
                return
            language = user.language

    if language in {"fa", "en"}:
        await send_welcome(message, message.from_user, language)
        return
    await message.answer(
        "زبان موردنظر خود را انتخاب کنید:\nChoose your language:",
        reply_markup=language_keyboard(),
    )


@router.callback_query(F.data.in_({"language_fa", "language_en"}))
async def choose_language(callback: CallbackQuery) -> None:
    language = callback.data.removeprefix("language_")
    if not await set_user_language(callback.from_user.id, language):
        await callback.answer("Please send /start again.", show_alert=True)
        return
    await callback.message.delete()
    await send_welcome(callback.message, callback.from_user, language)
    await callback.answer()

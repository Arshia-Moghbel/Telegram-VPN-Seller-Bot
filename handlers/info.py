from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from filters.button_text import ButtonTextFilter

from keyboards.info import connection_guides_keyboard, support_keyboard
from services.admin_service import get_content_settings, get_payment_settings, get_public_option_states, get_ui_labels
from services.content_service import GUIDE_CONTENT_KEYS
from services.localization import get_user_language

router = Router()


@router.message(ButtonTextFilter("ui_public_servers"))
async def show_servers(message: Message):
    content = await get_content_settings(await get_user_language(message.from_user.id))
    await message.answer(content["content_servers"])


@router.message(ButtonTextFilter("ui_public_guides"))
async def show_connection_guides(message: Message):
    language = await get_user_language(message.from_user.id)
    content = await get_content_settings(language)
    await message.answer(
        content["content_guides_menu"],
        reply_markup=connection_guides_keyboard(await get_ui_labels(language), await get_public_option_states()),
    )


@router.callback_query(F.data.startswith("guide_"))
async def show_connection_guide(callback: CallbackQuery):
    platform = callback.data.removeprefix("guide_")
    content_key = GUIDE_CONTENT_KEYS.get(platform)
    if content_key is None:
        await callback.answer("Guide not found." if await get_user_language(callback.from_user.id) == "en" else "راهنما پیدا نشد.", show_alert=True)
        return

    language = await get_user_language(callback.from_user.id)
    content = await get_content_settings(language)
    guide = content[content_key]

    await callback.message.edit_text(
        guide,
        reply_markup=connection_guides_keyboard(await get_ui_labels(language), await get_public_option_states()),
    )
    await callback.answer()


@router.message(ButtonTextFilter("ui_public_support"))
async def show_support(message: Message):
    payment_settings = await get_payment_settings()
    support_username = payment_settings["support_username"]
    if not support_username:
        content = await get_content_settings(await get_user_language(message.from_user.id))
        await message.answer(content["content_support_unavailable"])
        return

    language = await get_user_language(message.from_user.id)
    content = await get_content_settings(language)
    await message.answer(
        content["content_support"],
        reply_markup=support_keyboard(support_username, await get_ui_labels(language)),
    )

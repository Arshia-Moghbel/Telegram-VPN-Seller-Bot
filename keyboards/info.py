from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def tariffs_keyboard(plans) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for plan in plans:
        builder.button(
            text=f"خرید {plan.name} — {plan.price:,} تومان",
            callback_data=f"plan_{plan.id}",
        )
    builder.adjust(1)
    return builder.as_markup()


def connection_guides_keyboard(
    labels: dict[str, str], enabled: dict[str, bool] | None = None
) -> InlineKeyboardMarkup:
    enabled = enabled or {}
    platforms = ("android", "ios", "windows", "macos", "linux")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=labels[f"ui_guide_{platform}"], callback_data=f"guide_{platform}")]
            for platform in platforms
            if enabled.get(f"ui_guide_{platform}", True)
        ]
    )


def support_keyboard(username: str, labels: dict[str, str]) -> InlineKeyboardMarkup | None:
    normalized_username = username.strip().removeprefix("@")
    if not normalized_username:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=labels["ui_support_contact"],
                    url=f"https://t.me/{normalized_username}",
                )
            ]
        ]
    )

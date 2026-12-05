from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_menu(labels: dict[str, str], enabled: dict[str, bool] | None = None) -> ReplyKeyboardMarkup:
    enabled = enabled or {}

    def is_enabled(key: str) -> bool:
        return enabled.get(key, True)

    keyboard = []
    if is_enabled("ui_public_buy"):
        keyboard.append([KeyboardButton(text=labels["ui_public_buy"])])
    middle = []
    if is_enabled("ui_public_servers"):
        middle.append(KeyboardButton(text=labels["ui_public_servers"]))
    if is_enabled("ui_public_guides"):
        middle.append(KeyboardButton(text=labels["ui_public_guides"]))
    if middle:
        keyboard.append(middle)
    if is_enabled("ui_public_support"):
        keyboard.append([KeyboardButton(text=labels["ui_public_support"])])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

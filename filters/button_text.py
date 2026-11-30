from aiogram.filters import BaseFilter
from aiogram.types import Message

from services.admin_service import get_ui_labels
from services.localization import get_user_language


class ButtonTextFilter(BaseFilter):
    def __init__(self, key: str):
        self.key = key

    async def __call__(self, message: Message) -> bool:
        if not message.text:
            return False
        language = await get_user_language(message.from_user.id)
        return message.text == (await get_ui_labels(language))[self.key]

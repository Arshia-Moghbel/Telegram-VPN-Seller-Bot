import asyncio
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


async def main() -> None:
    with tempfile.TemporaryDirectory() as directory:
        os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{directory}/test.db"
        os.environ["BOT_TOKEN"] = "123456:ABCDEF_test_token"
        os.environ["ADMIN_ID"] = "1"

        from database.models import Plan, User
        from db import async_session, create_db, engine
        from handlers.start import welcome_heading
        from keyboards.admin import payment_settings_keyboard
        from models.order_status import OrderStatus
        from services.admin_service import (
            get_content_settings,
            get_editable_value,
            get_public_option_states,
            reset_editable_value,
            save_editable_value,
            save_payment_setting,
            toggle_public_option,
            get_ui_labels,
        )
        from services.coupon_service import create_coupon
        from services.localization import get_user_language, set_user_language
        from services.order_service import create_order

        await create_db()
        assert await save_payment_setting("content_servers", "سرور آزمایشی")
        assert (await get_content_settings())["content_servers"] == "سرور آزمایشی"

        async with async_session() as session:
            user = User(telegram_id=10, username="buyer")
            plan = Plan(name="Test", price=100_000, duration=24, duration_unit="hour", traffic="10GB")
            session.add_all((user, plan))
            await session.commit()
            await session.refresh(plan)
            plan_id = plan.id

        assert await set_user_language(10, "en")
        assert await get_user_language(10) == "en"
        assert (await get_ui_labels("en"))["ui_admin_content"] == "📝 Bot texts"
        assert (await get_ui_labels("en"))["ui_admin_servers"] == "🌐 Server management"
        assert (await get_content_settings("en"))["content_welcome"].startswith("Welcome")
        assert await save_editable_value("content_welcome", "en", "Welcome back!")
        assert (await get_content_settings("en"))["content_welcome"] == "Welcome back!"
        assert await reset_editable_value("content_welcome", "en")
        assert (await get_content_settings("en"))["content_welcome"].startswith("Welcome")
        assert await get_editable_value("content_welcome", "fa") is not None
        assert (await get_public_option_states())["ui_guide_linux"]
        assert await toggle_public_option("ui_guide_linux") is False
        assert not (await get_public_option_states())["ui_guide_linux"]
        assert welcome_heading(SimpleNamespace(full_name="Ada Lovelace", username="ada"), "en") == "Hello Ada Lovelace 👋\n\n"
        assert welcome_heading(SimpleNamespace(full_name="آدا", username="ada"), "fa") == "سلام آدا، خوش آمدید 👋\n\n"
        assert payment_settings_keyboard("en").inline_keyboard[0][0].text == "💳 Card number"

        await create_coupon("SAVE10", "percent", 10, 1)
        order = await create_order(10, plan_id, "save10")
        assert order is not None
        assert order.price == 90_000
        assert order.discount_amount == 10_000
        assert order.status == OrderStatus.PENDING_PAYMENT.value
        assert await create_order(10, plan_id, "save10") is None
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
    print("smoke tests: OK")

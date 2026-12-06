from aiogram.dispatcher.event.bases import SkipHandler
from html import escape
import logging

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select

from config import settings
from database.models import Order, Plan
from db import async_session
from keyboards.admin import (
    admin_panel_keyboard,
    back_to_admin_keyboard,
    button_settings_keyboard,
    cancel_admin_keyboard,
    content_settings_keyboard,
    content_group_keyboard,
    coupons_keyboard,
    confirm_plan_deletion_keyboard,
    orders_keyboard,
    plan_details_keyboard,
    plan_list_keyboard,
    plans_management_keyboard,
    payment_settings_keyboard,
    language_choice_keyboard,
    public_options_keyboard,
    receipt_review_keyboard,
    servers_keyboard,
    user_details_keyboard,
    users_keyboard,
)
from models.order_status import OrderStatus
from services.admin_service import (
    find_users,
    get_broadcast_recipient_ids,
    get_dashboard_stats,
    get_active_fulfillment_order_id,
    get_order,
    get_payment_settings,
    get_recent_orders,
    get_user,
    get_user_orders,
    get_users,
    get_ui_labels,
    get_editable_value,
    get_public_option_states,
    reset_editable_value,
    save_editable_value,
    set_active_fulfillment_order_id,
    set_user_blocked,
    toggle_public_option,
)
from services.plan_duration import format_duration, parse_duration
from services.coupon_service import create_coupon, get_coupons, normalize_coupon_code, toggle_coupon
from filters.admin import AdminFilter
from states.admin import AdminState
from states.coupon import CouponState
from states.fulfillment import FulfillmentState
from states.plan import PlanState
from states.server import ServerState
from services.provisioning_service import add_server, get_servers, select_server_for_provisioning
from services.localization import get_user_language

router = Router()
logger = logging.getLogger(__name__)

PAYMENT_SETTING_LABELS = {
    "payment_card": "شماره کارت",
    "card_owner": "نام صاحب حساب",
    "payment_bank": "بانک",
    "payment_reference": "شناسه پرداخت",
    "support_username": "پشتیبانی",
    "content_servers": "متن سرورها",
    "content_welcome": "پیام خوش‌آمد",
    "content_blocked": "پیام مسدودی",
    "content_guide_android": "آموزش اندروید",
    "content_guide_ios": "آموزش iPhone/iPad",
    "content_guide_windows": "آموزش ویندوز",
    "content_guide_macos": "آموزش مک",
    "content_guide_linux": "آموزش لینوکس",
    "content_guides_menu": "منوی آموزش اتصال",
    "content_support": "متن پشتیبانی",
    "content_support_unavailable": "پشتیبانی تنظیم نشده",
    "content_no_plans": "پلنی موجود نیست",
    "content_choose_plan": "متن خرید و پلن‌ها",
    "content_coupon_prompt": "درخواست کد تخفیف",
    "content_coupon_cancelled": "لغو کد تخفیف",
    "content_coupon_invalid": "کد تخفیف نامعتبر",
    "content_coupon_applied": "کد تخفیف اعمال شد",
    "content_coupon_active": "نمایش کد فعال",
    "content_coupon_expired": "کد منقضی شده",
    "content_payment_unavailable": "پرداخت غیرفعال",
    "content_payment_details_missing": "اطلاعات کارت موجود نیست",
    "content_order_created": "سفارش ثبت شد",
    "content_order_failed": "خطای ثبت سفارش",
    "content_receipt_cancelled": "لغو ارسال رسید",
    "content_receipt_unavailable": "رسید قابل دریافت نیست",
    "content_receipt_forward_failed": "خطای ارسال رسید",
    "content_receipt_received": "رسید دریافت شد",
    "content_order_not_found": "سفارش پیدا نشد",
    "content_receipt_image_only": "درخواست تصویر رسید",
    "ui_public_buy": "دکمهٔ خرید",
    "ui_public_servers": "دکمهٔ سرورها",
    "ui_public_guides": "دکمهٔ آموزش اتصال",
    "ui_public_support": "دکمهٔ پشتیبانی",
    "ui_coupon_enter": "دکمهٔ وارد کردن کد تخفیف",
    "ui_guide_android": "دکمهٔ اندروید",
    "ui_guide_ios": "دکمهٔ آیفون / آیپد",
    "ui_guide_windows": "دکمهٔ ویندوز",
    "ui_guide_macos": "دکمهٔ مک",
    "ui_guide_linux": "دکمهٔ لینوکس",
    "ui_support_contact": "دکمهٔ ارتباط با پشتیبانی",
    "ui_admin_plans": "دکمهٔ مدیریت پلن‌ها",
    "ui_admin_payment": "دکمهٔ تنظیمات پرداخت",
    "ui_admin_content": "دکمهٔ متن‌های ربات",
    "ui_admin_orders": "دکمهٔ سفارش‌ها",
    "ui_admin_users": "دکمهٔ کاربران",
    "ui_admin_stats": "دکمهٔ آمار",
    "ui_admin_broadcast": "دکمهٔ ارسال همگانی",
    "ui_admin_coupons": "دکمهٔ کدهای تخفیف",
    "ui_admin_buttons": "دکمهٔ تنظیم دکمه‌ها",
}

SETTING_LABELS_EN = {
    "payment_card": "Card number", "card_owner": "Account holder", "payment_bank": "Bank",
    "payment_reference": "Payment reference", "support_username": "Support username",
    "content_servers": "Servers text", "content_welcome": "Welcome message",
    "content_blocked": "Blocked message", "content_guide_android": "Android guide",
    "content_guide_ios": "iPhone/iPad guide", "content_guide_windows": "Windows guide",
    "content_guide_macos": "macOS guide", "content_guide_linux": "Linux guide",
    "content_guides_menu": "Connection guides menu", "content_support": "Support text",
    "content_support_unavailable": "Support not configured", "content_no_plans": "No plans available",
    "content_choose_plan": "Purchase and plans text", "content_coupon_prompt": "Coupon code prompt",
    "content_coupon_cancelled": "Coupon cancelled", "content_coupon_invalid": "Invalid coupon",
    "content_coupon_applied": "Coupon applied", "content_coupon_active": "Active coupon display",
    "content_coupon_expired": "Coupon expired", "content_payment_unavailable": "Payments unavailable",
    "content_payment_details_missing": "Card details missing", "content_order_created": "Order created",
    "content_order_failed": "Order creation failed", "content_receipt_cancelled": "Receipt upload cancelled",
    "content_receipt_unavailable": "Receipt unavailable", "content_receipt_forward_failed": "Receipt forwarding failed",
    "content_receipt_received": "Receipt received", "content_order_not_found": "Order not found",
    "content_receipt_image_only": "Receipt image prompt",
}


def setting_label(key: str, interface_language: str) -> str | None:
    """Return the administrative label in the admin's selected interface language."""
    if interface_language == "en":
        return SETTING_LABELS_EN.get(key, PAYMENT_SETTING_LABELS.get(key))
    return PAYMENT_SETTING_LABELS.get(key)


def is_admin(user_id: int) -> bool:
    return user_id == settings.admin_id


def plan_text(plan: Plan) -> str:
    status = "فعال" if plan.is_active else "غیرفعال"
    return (
        f"📦 {plan.name}\n\n"
        f"💰 قیمت: {plan.price:,} تومان\n"
        f"📅 مدت: {format_duration(plan.duration, plan.duration_unit)}\n"
        f"📶 حجم: {plan.traffic}\n"
        f"📝 توضیحات: {plan.description or '—'}\n"
        f"⚙️ وضعیت: {status}"
    )


@router.message(AdminFilter(), StateFilter("*"), F.text.casefold().in_({"cancel", "لغو"}))
async def cancel_admin_flow(message: Message, state: FSMContext):
    await state.clear()
    language = await get_user_language(message.from_user.id)
    await message.answer("✅ Operation cancelled." if language == "en" else "✅ عملیات لغو شد.", reply_markup=back_to_admin_keyboard(language))


@router.callback_query(F.data == "admin_cancel_flow")
async def cancel_admin_flow_button(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    await state.clear()
    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text(
        "🛠 Admin panel" if language == "en" else "🛠 پنل مدیریت",
        reply_markup=admin_panel_keyboard(await get_ui_labels(language)),
    )
    await callback.answer("Operation cancelled." if language == "en" else "عملیات لغو شد.")


@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ شما دسترسی به این بخش را ندارید.")
        return

    language = await get_user_language(message.from_user.id)
    await message.answer(
        "🛠 Admin panel" if language == "en" else "🛠 پنل مدیریت",
        reply_markup=admin_panel_keyboard(await get_ui_labels(language)),
    )


@router.callback_query(F.data == "admin_home")
async def show_admin_home(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text(
        "🛠 Admin panel" if language == "en" else "🛠 پنل مدیریت",
        reply_markup=admin_panel_keyboard(await get_ui_labels(language)),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_plans")
async def open_plans_management(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text("📦 Manage plans" if language == "en" else "📦 مدیریت پلن‌ها", reply_markup=plans_management_keyboard(language))
    await callback.answer()


@router.callback_query(F.data == "admin_payment")
async def show_payment_settings(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    payment_settings = await get_payment_settings()
    language = await get_user_language(callback.from_user.id)
    if language == "en":
        text = (
            "💳 Payment settings\n\n"
            f"Card number: {payment_settings['payment_card'] or '—'}\n"
            f"Account holder: {payment_settings['card_owner'] or '—'}\n"
            f"Bank: {payment_settings['payment_bank'] or '—'}\n"
            f"Payment reference: {payment_settings['payment_reference'] or '—'}\n"
            f"Support: {payment_settings['support_username'] or '—'}"
        )
    else:
        text = (
            "💳 تنظیمات پرداخت\n\n"
            f"شماره کارت: {payment_settings['payment_card'] or '—'}\n"
            f"نام صاحب حساب: {payment_settings['card_owner'] or '—'}\n"
            f"بانک: {payment_settings['payment_bank'] or '—'}\n"
            f"شناسه پرداخت: {payment_settings['payment_reference'] or '—'}\n"
            f"پشتیبانی: {payment_settings['support_username'] or '—'}"
        )
    await callback.message.edit_text(
        text, reply_markup=payment_settings_keyboard(language),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_buttons")
async def show_button_settings(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    language = await get_user_language(callback.from_user.id)
    labels = await get_ui_labels(language)
    await callback.message.edit_text(
        "🔘 Button settings\n\nSelect a button to preview both its Persian and English text, then choose the language to edit."
        if language == "en" else "🔘 تنظیم دکمه‌ها\n\nهر دکمه را انتخاب کنید؛ سپس متن فعلی فارسی و انگلیسی را می‌بینید و زبانِ موردنظر را ویرایش می‌کنید.",
        reply_markup=button_settings_keyboard(labels, language),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_menu")
async def show_public_menu_options(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text(
        "🧩 Menu options\n\nSelect an option to enable or disable it. Disabled options are hidden from user menus; users receive the new menu with /start."
        if language == "en" else "🧩 گزینه‌های منو\n\nروی هر گزینه بزنید تا فعال/غیرفعال شود. گزینه‌های غیرفعال از منوی کاربران پنهان می‌شوند؛ با /start منوی تازه را می‌گیرند.",
        reply_markup=public_options_keyboard(
            await get_ui_labels(language),
            await get_public_option_states(),
            language,
        ),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_menu_toggle_"))
async def toggle_public_menu_option(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    key = callback.data.removeprefix("admin_menu_toggle_")
    enabled = await toggle_public_option(key)
    if enabled is None:
        await callback.answer("گزینه نامعتبر است.", show_alert=True)
        return
    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_reply_markup(
        reply_markup=public_options_keyboard(
            await get_ui_labels(language),
            await get_public_option_states(),
            language,
        )
    )
    await callback.answer(("Enabled." if enabled else "Disabled.") if language == "en" else ("فعال شد." if enabled else "غیرفعال شد."))


@router.callback_query(F.data == "admin_coupons")
async def show_coupons(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    coupons = await get_coupons()
    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text(
        "🎟 Discount codes\n\nSelect a code to enable or disable it." if language == "en" else "🎟 کدهای تخفیف\n\nبرای غیرفعال/فعال‌کردن یک کد، روی آن بزنید.",
        reply_markup=coupons_keyboard(coupons, language),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_servers")
async def show_servers_management(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    servers = await get_servers()
    language = await get_user_language(callback.from_user.id)
    text = "🌐 Server management\n\n" if language == "en" else "🌐 مدیریت سرورها\n\n"
    text += ("No servers are registered yet." if not servers else "Automatic selection uses capacity and priority.") if language == "en" else ("هنوز سروری ثبت نشده است." if not servers else "انتخاب خودکار بر اساس ظرفیت و اولویت انجام می‌شود.")
    await callback.message.edit_text(text, reply_markup=servers_keyboard(servers, language))
    await callback.answer()


@router.callback_query(F.data == "server_add")
async def request_server(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    await state.set_state(ServerState.waiting_for_server)
    await callback.message.answer(
        "مشخصات سرور را به این شکل بفرستید:\n"
        "نام | موقعیت | پروتکل | اولویت | ظرفیت\n\n"
        "نمونه: Germany-1 | آلمان | VLESS | 10 | 200",
        reply_markup=cancel_admin_keyboard(),
    )
    await callback.answer()


@router.message(ServerState.waiting_for_server, F.text)
async def save_server(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    parts = [part.strip() for part in message.text.split("|")]
    if len(parts) != 5:
        await message.answer("فرمت باید دقیقاً شامل ۵ بخش جداشده با | باشد.")
        return
    name, location, protocol, priority_text, capacity_text = parts
    try:
        priority = int(priority_text)
        capacity = None if capacity_text in {"", "-", "نامحدود", "unlimited"} else int(capacity_text)
        if not name or priority < 0 or (capacity is not None and capacity <= 0):
            raise ValueError
        server = await add_server(name, location, protocol, priority, capacity)
    except Exception:
        logger.exception("Could not add VPN server")
        await message.answer("مشخصات نامعتبر است یا این نام قبلاً ثبت شده است.")
        return
    await state.clear()
    await message.answer(f"✅ سرور «{server.name}» ثبت شد.", reply_markup=back_to_admin_keyboard())


@router.callback_query(F.data == "coupon_add")
async def add_coupon(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    await state.set_state(CouponState.creating_code)
    await callback.message.answer(
        "کد تخفیف را وارد کنید (مثلاً WELCOME10)، یا «cancel» برای انصراف.",
        reply_markup=cancel_admin_keyboard(),
    )
    await callback.answer()


@router.message(CouponState.creating_code, F.text)
async def coupon_code(message: Message, state: FSMContext):
    code = normalize_coupon_code(message.text)
    if not code or len(code) > 50 or not code.replace("_", "").isalnum():
        await message.answer("کد فقط می‌تواند شامل حروف، عدد و _ باشد.")
        return
    await state.update_data(coupon_code=code)
    await state.set_state(CouponState.creating_type)
    await message.answer("نوع تخفیف را وارد کنید: «درصد» یا «تومان».")


@router.message(CouponState.creating_type, F.text)
async def coupon_type(message: Message, state: FSMContext):
    value = message.text.strip().casefold()
    if value in {"درصد", "percent", "%"}:
        discount_type = "percent"
    elif value in {"تومان", "fixed"}:
        discount_type = "fixed"
    else:
        await message.answer("فقط «درصد» یا «تومان» وارد کنید.")
        return
    await state.update_data(coupon_type=discount_type)
    await state.set_state(CouponState.creating_value)
    await message.answer("مقدار تخفیف را وارد کنید:")


@router.message(CouponState.creating_value, F.text)
async def coupon_value(message: Message, state: FSMContext):
    try:
        value = int(message.text.replace(",", "").strip())
        coupon_type = (await state.get_data())["coupon_type"]
        if value <= 0 or (coupon_type == "percent" and value > 100):
            raise ValueError
    except ValueError:
        await message.answer("مقدار نامعتبر است؛ درصد باید بین ۱ تا ۱۰۰ باشد.")
        return
    await state.update_data(coupon_value=value)
    await state.set_state(CouponState.creating_limit)
    await message.answer("حداکثر دفعات استفاده را وارد کنید، یا «نامحدود» بنویسید:")


@router.message(CouponState.creating_limit, F.text)
async def coupon_limit(message: Message, state: FSMContext):
    raw_value = message.text.strip().casefold()
    try:
        limit = None if raw_value in {"نامحدود", "unlimited", "-"} else int(raw_value)
        if limit is not None and limit <= 0:
            raise ValueError
    except ValueError:
        await message.answer("یک عدد مثبت یا «نامحدود» وارد کنید.")
        return
    data = await state.get_data()
    try:
        coupon = await create_coupon(data["coupon_code"], data["coupon_type"], data["coupon_value"], limit)
    except Exception:
        logger.exception("Could not create coupon")
        await message.answer("این کد قبلاً وجود دارد یا ذخیره‌سازی ناموفق بود.")
        return
    await state.clear()
    await message.answer(f"✅ کد تخفیف «{coupon.code}» ساخته شد.", reply_markup=back_to_admin_keyboard())


@router.callback_query(F.data.regexp(r"^coupon_toggle_\d+$"))
async def change_coupon_status(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    coupon = await toggle_coupon(int(callback.data.rsplit("_", 1)[1]))
    if coupon is None:
        await callback.answer("کد پیدا نشد.", show_alert=True)
        return
    coupons = await get_coupons()
    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text("🎟 Discount codes" if language == "en" else "🎟 کدهای تخفیف", reply_markup=coupons_keyboard(coupons, language))
    await callback.answer("Code status changed." if language == "en" else "وضعیت کد تغییر کرد.")


@router.callback_query(F.data == "admin_content")
async def show_content_settings(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    language = await get_user_language(callback.from_user.id)
    text = (
        "📝 Bot texts\n\nEdit every customer-facing text here. Changes are saved in the database "
        "and remain after a restart."
        if language == "en"
        else "📝 متن‌های ربات\n\nهمهٔ متن‌های کاربر را از این بخش ویرایش کنید. "
        "تغییرات در دیتابیس ذخیره می‌شوند و پس از ری‌استارت باقی می‌مانند."
    )
    await callback.message.edit_text(text, reply_markup=content_settings_keyboard(language))
    await callback.answer()


@router.callback_query(F.data == "admin_content_coupons")
async def show_coupon_content_settings(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text(
        "🎟 Discount texts" if language == "en" else "🎟 متن‌های تخفیف",
        reply_markup=content_group_keyboard((
            "content_coupon_prompt", "content_coupon_cancelled", "content_coupon_invalid",
            "content_coupon_applied", "content_coupon_active", "content_coupon_expired",
        ), language),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_content_payment")
async def show_payment_content_settings(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    language = await get_user_language(callback.from_user.id)
    await callback.message.edit_text(
        "💳 Payment texts" if language == "en" else "💳 متن‌های پرداخت",
        reply_markup=content_group_keyboard((
            "content_payment_unavailable", "content_payment_details_missing", "content_order_created",
            "content_order_failed", "content_receipt_cancelled", "content_receipt_unavailable",
            "content_receipt_forward_failed", "content_receipt_received", "content_order_not_found",
            "content_receipt_image_only",
        ), language),
    )
    await callback.answer()


def preview_text(value: str) -> str:
    """Keep a bilingual preview within Telegram's message limit."""
    return value if len(value) <= 1500 else f"{value[:1500]}\n…"


@router.callback_query(F.data.regexp(r"^admin_setting_language_(fa|en)_.+$"))
async def choose_setting_language(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    _, _, _, language, key = callback.data.split("_", maxsplit=4)
    interface_language = await get_user_language(callback.from_user.id)
    label = setting_label(key, interface_language)
    if label is None:
        await callback.answer("تنظیمات نامعتبر است.", show_alert=True)
        return
    await state.set_state(AdminState.waiting_for_setting_value)
    await state.update_data(setting_key=key, setting_language=language)
    current_value = await get_editable_value(key, language)
    current_language = "Persian" if language == "fa" else "English"
    if interface_language == "en":
        prompt = (
            f"Current {label} text ({current_language}):\n\n{preview_text(current_value or '—')}\n\n"
            "Send the replacement text (up to 4,000 characters):"
        )
    else:
        prompt = (
            f"متن فعلی «{label}» ({'فارسی' if language == 'fa' else 'English'}):\n\n"
            f"{preview_text(current_value or '—')}\n\n"
            "مقدار جدید را ارسال کنید (حداکثر ۴۰۰۰ کاراکتر):"
        )
    await callback.message.answer(prompt, reply_markup=cancel_admin_keyboard(interface_language))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^admin_reset_setting_(fa|en)_.+$"))
async def reset_setting_to_default(callback: CallbackQuery, state: FSMContext):
    """Discard a custom value and fall back to the built-in text for that language."""
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    _, _, _, language, key = callback.data.split("_", maxsplit=4)
    interface_language = await get_user_language(callback.from_user.id)
    label = setting_label(key, interface_language)
    if label is None or not await reset_editable_value(key, language):
        await callback.answer(
            "Invalid setting." if interface_language == "en" else "تنظیمات نامعتبر است.",
            show_alert=True,
        )
        return

    await state.clear()
    restored_value = await get_editable_value(key, language)
    language_name = "Persian" if language == "fa" else "English"
    if interface_language == "en":
        text = (
            f"♻️ Restored the {language_name} default for {label}.\n\n"
            f"Current {language_name} default:\n{preview_text(restored_value or '—')}"
        )
    else:
        text = (
            f"♻️ متن پیش‌فرض {('فارسی' if language == 'fa' else 'English')} برای «{label}» بازگردانی شد.\n\n"
            f"متن فعلی پیش‌فرض:\n{preview_text(restored_value or '—')}"
        )
    await callback.message.answer(text, reply_markup=back_to_admin_keyboard(interface_language))
    await callback.answer()


@router.callback_query(F.data.startswith("admin_setting_"))
async def choose_setting(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    key = callback.data.removeprefix("admin_setting_")
    interface_language = await get_user_language(callback.from_user.id)
    label = setting_label(key, interface_language)
    if label is None:
        await callback.answer("تنظیمات نامعتبر است.", show_alert=True)
        return

    is_localized = key.startswith("content_") or key.startswith("ui_")
    persian_value = await get_editable_value(key, "fa")
    english_value = await get_editable_value(key, "en") if is_localized else None
    persian_heading = "Persian" if interface_language == "en" else "فارسی"
    preview = f"📝 «{label}»\n\n🇮🇷 {persian_heading}:\n{preview_text(persian_value or '—')}"
    if english_value is not None:
        preview += f"\n\n🇬🇧 English:\n{preview_text(english_value)}"
    await callback.message.answer(
        preview,
        reply_markup=language_choice_keyboard(key, allow_english=is_localized, language=interface_language),
    )
    await callback.answer()


@router.message(AdminState.waiting_for_setting_value, F.text)
async def save_payment_setting_value(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()
    key = data.get("setting_key")
    language = data.get("setting_language", "fa")
    value = message.text.strip()
    interface_language = await get_user_language(message.from_user.id)
    if not key or not value:
        await message.answer("Invalid value. Please try again." if interface_language == "en" else "مقدار نامعتبر است. دوباره تلاش کنید.")
        return
    if len(value) > 4000:
        await message.answer("Text must not exceed 4,000 characters." if interface_language == "en" else "متن نباید بیشتر از ۴۰۰۰ کاراکتر باشد.")
        return

    if not await save_editable_value(key, language, value):
        await message.answer("Invalid setting." if interface_language == "en" else "تنظیمات نامعتبر است.")
        await state.clear()
        return
    await state.clear()
    await message.answer(
        "✅ Settings saved." if interface_language == "en" else "✅ تنظیمات ذخیره شد.",
        reply_markup=back_to_admin_keyboard(interface_language),
    )


@router.callback_query(F.data == "admin_stats")
async def show_admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    stats = await get_dashboard_stats()
    language = await get_user_language(callback.from_user.id)
    text = (
        "📊 Statistics\n\n"
        f"👥 Users: {stats['total_users']:,}\n📑 Orders today: {stats['today_orders']:,}\n"
        f"💰 Sales today: {stats['today_sales']:,} tomans\n💵 Total sales: {stats['total_sales']:,} tomans\n"
        f"⏳ Pending payments: {stats['pending_payments']:,}"
        if language == "en" else "📊 آمار\n\n"
        f"👥 تعداد کاربران: {stats['total_users']:,}\n📑 سفارش‌های امروز: {stats['today_orders']:,}\n"
        f"💰 فروش امروز: {stats['today_sales']:,} تومان\n💵 کل فروش: {stats['total_sales']:,} تومان\n"
        f"⏳ پرداخت‌های معلق: {stats['pending_payments']:,}"
    )
    await callback.message.edit_text(text, reply_markup=back_to_admin_keyboard(language))
    await callback.answer()


@router.callback_query(F.data == "admin_orders")
async def show_orders(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    orders = await get_recent_orders()
    language = await get_user_language(callback.from_user.id)
    if not orders:
        await callback.message.edit_text("📑 No orders have been created yet." if language == "en" else "📑 هنوز سفارشی ثبت نشده است.", reply_markup=back_to_admin_keyboard(language))
    else:
        await callback.message.edit_text("📑 Recent orders:" if language == "en" else "📑 آخرین سفارش‌ها:", reply_markup=orders_keyboard(orders, language))
    await callback.answer()


@router.callback_query(F.data.startswith("admin_order_"))
async def show_order_details(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    order_id = int(callback.data.removeprefix("admin_order_"))
    order = await get_order(order_id)
    if order is None:
        await callback.answer("سفارش پیدا نشد.", show_alert=True)
        return

    username = f"@{order.user.username}" if order.user.username else "—"
    language = await get_user_language(callback.from_user.id)
    text = (
        f"📑 Order #{order.id}\n\n👤 User: {order.user.telegram_id} ({username})\n📦 Plan: {order.plan.name}\n"
        f"💰 Amount: {order.price:,} tomans\n⚙️ Status: {order.status}\n📅 Created: {order.created_at:%Y-%m-%d %H:%M}"
        if language == "en" else
        f"📑 سفارش #{order.id}\n\n👤 کاربر: {order.user.telegram_id} ({username})\n📦 پلن: {order.plan.name}\n"
        f"💰 مبلغ: {order.price:,} تومان\n⚙️ وضعیت: {order.status}\n📅 زمان: {order.created_at:%Y-%m-%d %H:%M}"
    )
    await callback.message.edit_text(
        text, reply_markup=back_to_admin_keyboard(language),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_users")
async def show_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    users = await get_users()
    language = await get_user_language(callback.from_user.id)
    if not users:
        await callback.message.edit_text(
            "👥 No users have registered yet." if language == "en" else "👥 هنوز کاربری ثبت نشده است.",
            reply_markup=back_to_admin_keyboard(language),
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "👥 Recent users:\n\nSelect a user to view details." if language == "en" else "👥 کاربران اخیر:\n\nبرای مشاهدهٔ جزئیات، یک کاربر را انتخاب کنید.",
        reply_markup=users_keyboard(users, language),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_users_search")
async def request_user_search(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    await state.set_state(AdminState.waiting_for_user_query)
    language = await get_user_language(callback.from_user.id)
    await callback.message.answer("Send the user's Telegram ID or username:" if language == "en" else "شناسه تلگرام یا نام کاربری کاربر را ارسال کنید:", reply_markup=cancel_admin_keyboard(language))
    await callback.answer()


@router.message(AdminState.waiting_for_user_query, F.text)
async def search_users(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    users = await find_users(message.text)
    language = await get_user_language(message.from_user.id)
    await state.clear()
    if not users:
        await message.answer("No users found." if language == "en" else "کاربری پیدا نشد.", reply_markup=back_to_admin_keyboard(language))
        return
    await message.answer("👥 Search results:" if language == "en" else "👥 نتیجهٔ جستجو:", reply_markup=users_keyboard(users, language))


@router.callback_query(F.data.startswith("admin_user_orders_"))
async def show_user_orders(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    user_id = int(callback.data.removeprefix("admin_user_orders_"))
    orders = await get_user_orders(user_id)
    language = await get_user_language(callback.from_user.id)
    if not orders:
        await callback.message.edit_text("🧾 This user has no orders yet." if language == "en" else "🧾 این کاربر هنوز سفارشی ندارد.", reply_markup=back_to_admin_keyboard(language))
    else:
        await callback.message.edit_text("🧾 User purchase history:" if language == "en" else "🧾 سوابق خرید کاربر:", reply_markup=orders_keyboard(orders, language))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^admin_user_(block|unblock)_\d+$"))
async def change_user_block_status(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    _, _, action, user_id = callback.data.split("_", maxsplit=3)
    user = await set_user_blocked(int(user_id), action == "block")
    if user is None:
        await callback.answer("کاربر پیدا نشد.", show_alert=True)
        return
    await callback.message.edit_text(
        f"✅ وضعیت کاربر {user.telegram_id} به‌روزرسانی شد.",
        reply_markup=user_details_keyboard(user.id, user.is_blocked),
    )
    await callback.answer()


@router.callback_query(F.data.regexp(r"^admin_user_\d+$"))
async def show_user_details(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    user_id = int(callback.data.removeprefix("admin_user_"))
    user = await get_user(user_id)
    if user is None:
        await callback.answer("کاربر پیدا نشد.", show_alert=True)
        return

    username = f"@{user.username}" if user.username else "—"
    status = "مسدود" if user.is_blocked else "فعال"
    await callback.message.edit_text(
        f"👤 کاربر\n\n"
        f"شناسه تلگرام: {user.telegram_id}\n"
        f"نام کاربری: {username}\n"
        f"وضعیت: {status}\n"
        f"عضویت: {user.created_at:%Y-%m-%d %H:%M}",
        reply_markup=user_details_keyboard(user.id, user.is_blocked),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_broadcast")
async def request_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    await state.set_state(AdminState.waiting_for_broadcast)
    await callback.message.answer("متن پیام همگانی را ارسال کنید:", reply_markup=cancel_admin_keyboard())
    await callback.answer()


@router.message(AdminState.waiting_for_broadcast, F.text)
async def send_broadcast(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        return

    recipient_ids = await get_broadcast_recipient_ids()
    sent_count = 0
    for recipient_id in recipient_ids:
        try:
            await bot.send_message(recipient_id, message.text)
            sent_count += 1
        except TelegramAPIError:
            logger.warning("Broadcast delivery failed for Telegram user %s", recipient_id)
            continue

    await state.clear()
    await message.answer(
        f"✅ پیام همگانی برای {sent_count:,} کاربر ارسال شد.",
        reply_markup=back_to_admin_keyboard(),
    )


@router.callback_query(F.data == "plan_list")
async def list_plans(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    async with async_session() as session:
        plans = (
            await session.execute(
                select(Plan).where(Plan.is_deleted.is_(False)).order_by(Plan.id)
            )
        ).scalars().all()

    await callback.message.edit_text(
        "📋 یکی از پلن‌ها را انتخاب کنید:",
        reply_markup=plan_list_keyboard(plans),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("plan_open_"))
async def open_plan(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    plan_id = int(callback.data.removeprefix("plan_open_"))
    async with async_session() as session:
        plan = await session.get(Plan, plan_id)

    if plan is None:
        await callback.answer("پلن پیدا نشد.", show_alert=True)
        return

    await callback.message.edit_text(
        plan_text(plan), reply_markup=plan_details_keyboard(plan.id, plan.is_active)
    )
    await callback.answer()


@router.callback_query(F.data == "plan_add")
async def add_plan(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    await state.clear()
    await state.set_state(PlanState.creating_name)
    await callback.message.answer("نام پلن جدید را بفرستید:", reply_markup=cancel_admin_keyboard())
    await callback.answer()


@router.message(PlanState.creating_name, F.text)
async def create_plan_name(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(name=message.text.strip())
    await state.set_state(PlanState.creating_price)
    await message.answer("قیمت پلن را فقط به تومان و با رقم وارد کنید (مثلاً 150000):")


@router.message(PlanState.creating_price, F.text)
async def create_plan_price(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        price = int(message.text.replace(",", "").strip())
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer("قیمت باید یک عدد مثبت باشد.")
        return
    await state.update_data(price=price)
    await state.set_state(PlanState.creating_duration)
    await message.answer(
        "مدت اشتراک را وارد کنید؛ مثلاً «1 ماه»، «0.01 ماه» یا «24 ساعت».\n"
        "اگر فقط عدد بفرستید، واحد آن ماه در نظر گرفته می‌شود."
    )


@router.message(PlanState.creating_duration, F.text)
async def create_plan_duration(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        duration, duration_unit = parse_duration(message.text)
    except ValueError:
        await message.answer("مدت نامعتبر است. نمونهٔ درست: «0.01 ماه» یا «24 ساعت».")
        return
    await state.update_data(duration=duration, duration_unit=duration_unit)
    await state.set_state(PlanState.creating_traffic)
    await message.answer("حجم را وارد کنید (مثلاً 100GB یا نامحدود):")


@router.message(PlanState.creating_traffic, F.text)
async def create_plan_traffic(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(traffic=message.text.strip())
    await state.set_state(PlanState.creating_description)
    await message.answer("توضیح کوتاه پلن را بفرستید، یا «-» برای نداشتن توضیح:")


@router.message(PlanState.creating_description, F.text)
async def create_plan_description(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    data = await state.get_data()
    description = message.text.strip()
    async with async_session() as session:
        plan = Plan(**data, description=None if description == "-" else description)
        session.add(plan)
        await session.commit()
        await session.refresh(plan)
    await state.clear()
    await message.answer(
        f"✅ پلن جدید اضافه شد.\n\n{plan_text(plan)}",
        reply_markup=plan_details_keyboard(plan.id, plan.is_active),
    )


@router.callback_query(F.data.startswith("plan_edit_"))
async def edit_plan(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    _, _, plan_id, field = callback.data.split("_", maxsplit=3)
    await state.set_state(PlanState.editing_field)
    await state.update_data(plan_id=int(plan_id), field=field)
    labels = {
        "name": "نام",
        "price": "قیمت",
        "duration": "مدت",
        "traffic": "حجم",
        "description": "توضیحات",
    }
    await callback.message.answer(f"مقدار جدید «{labels[field]}» را بفرستید:")
    await callback.answer()


@router.message(PlanState.editing_field, F.text)
async def save_plan_edit(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()
    field = data["field"]
    value = message.text.strip()
    try:
        if field == "price":
            value = int(value.replace(",", ""))
            if value <= 0:
                raise ValueError
        elif field == "duration":
            value, duration_unit = parse_duration(value)
    except ValueError:
        await message.answer("یک مقدار مثبت وارد کنید. برای مدت: «0.01 ماه» یا «24 ساعت».")
        return

    if field == "description" and value == "-":
        value = None
    async with async_session() as session:
        plan = await session.get(Plan, data["plan_id"])
        if plan is None:
            await message.answer("پلن پیدا نشد.")
            await state.clear()
            return
        setattr(plan, field, value)
        if field == "duration":
            plan.duration_unit = duration_unit
        await session.commit()
        await session.refresh(plan)
    await state.clear()
    await message.answer(
        f"✅ پلن ویرایش شد.\n\n{plan_text(plan)}",
        reply_markup=plan_details_keyboard(plan.id, plan.is_active),
    )


@router.callback_query(F.data.startswith("plan_toggle_"))
async def toggle_plan(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return
    plan_id = int(callback.data.removeprefix("plan_toggle_"))
    async with async_session() as session:
        plan = await session.get(Plan, plan_id)
        if plan is None:
            await callback.answer("پلن پیدا نشد.", show_alert=True)
            return
        plan.is_active = not plan.is_active
        await session.commit()
        await session.refresh(plan)
    await callback.message.edit_text(
        plan_text(plan), reply_markup=plan_details_keyboard(plan.id, plan.is_active)
    )
    await callback.answer("وضعیت پلن تغییر کرد.")


@router.callback_query(F.data.regexp(r"^plan_delete_\d+$"))
async def request_plan_deletion(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    plan_id = int(callback.data.removeprefix("plan_delete_"))
    async with async_session() as session:
        plan = await session.get(Plan, plan_id)
        if plan is None or plan.is_deleted:
            await callback.answer("پلن پیدا نشد.", show_alert=True)
            return
        has_orders = (
            await session.execute(select(Order.id).where(Order.plan_id == plan_id).limit(1))
        ).scalar_one_or_none()

    history_note = (
        "این پلن سفارش‌های قبلی دارد. پس از حذف، جزئیات سفارش‌ها و تاریخچه حفظ می‌شوند."
        if has_orders is not None
        else "این پلن هنوز سفارشی ندارد."
    )
    await callback.message.edit_text(
        f"🗑 حذف پلن\n\n{plan_text(plan)}\n\n{history_note}\n\n"
        "پس از تأیید، پلن دیگر برای خرید یا مدیریت نمایش داده نمی‌شود.",
        reply_markup=confirm_plan_deletion_keyboard(plan.id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("plan_delete_confirm_"))
async def confirm_plan_deletion(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("دسترسی ندارید.", show_alert=True)
        return

    plan_id = int(callback.data.removeprefix("plan_delete_confirm_"))
    async with async_session() as session:
        plan = await session.get(Plan, plan_id)
        if plan is None or plan.is_deleted:
            await callback.answer("پلن پیدا نشد یا قبلاً حذف شده است.", show_alert=True)
            return
        plan.is_active = False
        plan.is_deleted = True
        await session.commit()

    await callback.message.edit_text(
        "✅ پلن حذف شد و دیگر برای خرید نمایش داده نمی‌شود.\n\n"
        "اطلاعات آن در سفارش‌ها و تاریخچهٔ قبلی محفوظ است.",
        reply_markup=plans_management_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.regexp(r"^approve_order_\d+$"))
async def approve_order(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Access denied", show_alert=True)
        return

    order_id = int(callback.data.split("_")[-1])
    active_order_id = await get_active_fulfillment_order_id()
    if active_order_id is not None:
        active_order = await get_order(active_order_id)
        if active_order is not None and active_order.status == OrderStatus.PAID.value:
            await callback.answer(
                f"ابتدا کانفیگ سفارش #{active_order_id} را ارسال کنید.", show_alert=True
            )
            return
        await set_active_fulfillment_order_id(None)

    async with async_session() as session:
        order = (await session.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
        if order is None:
            await callback.answer("Order not found.", show_alert=True)
            return
        if order.status != OrderStatus.WAITING_REVIEW.value:
            await callback.answer("این سفارش قبلاً بررسی شده است.", show_alert=True)
            return
        order.status = OrderStatus.PAID.value
        await session.commit()

    selection = await select_server_for_provisioning(order.id)
    await set_active_fulfillment_order_id(order.id)
    await callback.message.edit_caption(
        caption=(callback.message.caption or "") + "\n\n✅ پرداخت تایید شد.",
        reply_markup=None,
    )
    await state.set_state(FulfillmentState.waiting_for_config)
    await state.update_data(order_id=order.id)
    await callback.message.answer(
        f"پرداخت سفارش #{order.id} تایید شد.\n\n"
        + (
            f"سرور منتخب: {selection.server_name}\n"
            "پس از اتصال پنل VPN در آینده، ارسال کانفیگ خودکار می‌شود. "
            "فعلاً کانفیگ را به‌صورت متن ارسال کنید."
            if selection
            else "حالا کانفیگ VPN این کاربر را به‌صورت متن ارسال کنید تا برای او فرستاده شود."
        )
    )
    await callback.answer("حالا کانفیگ را ارسال کنید.")


async def deliver_config(message: Message, bot: Bot, order_id: int) -> bool:
    """Send first, then mark complete, so a failed Telegram call is retryable."""
    if order_id is None:
        return False

    async with async_session() as session:
        order = await session.get(Order, order_id)
        if order is None:
            await message.answer("سفارش پیدا نشد.")
            return False
        if order.status != OrderStatus.PAID.value:
            await message.answer("این سفارش در وضعیت آمادهٔ ارسال کانفیگ نیست.")
            return False
        await session.refresh(order, attribute_names=["user"])
        user_id = order.user.telegram_id

    try:
        await bot.send_message(
            chat_id=user_id,
            text=(
                "✅ پرداخت شما تایید شد.\n\n"
                "🔐 کانفیگ VPN شما:\n"
                f"<code>{escape(message.text)}</code>\n\n"
                "برای راهنمای اتصال، با پشتیبانی در تماس باشید."
            ),
            parse_mode="HTML",
        )
    except TelegramAPIError:
        await message.answer("❌ ارسال کانفیگ ناموفق بود؛ لطفاً دوباره تلاش کنید.")
        return False

    async with async_session() as session:
        order = await session.get(Order, order_id)
        if order is None or order.status != OrderStatus.PAID.value:
            await message.answer("وضعیت سفارش هنگام ثبت نهایی تغییر کرد. آن را بررسی کنید.")
            return False
        order.status = OrderStatus.COMPLETED.value
        await session.commit()
    await set_active_fulfillment_order_id(None)
    await message.answer(f"✅ کانفیگ برای کاربر سفارش #{order_id} ارسال شد.")
    return True


@router.message(FulfillmentState.waiting_for_config, F.text)
async def send_config_to_user(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        return
    order_id = (await state.get_data()).get("order_id")
    if order_id is None:
        order_id = await get_active_fulfillment_order_id()
    if order_id is None:
        await state.clear()
        await message.answer("سفارش آمادهٔ ارسال کانفیگ پیدا نشد.")
        return
    if await deliver_config(message, bot, order_id):
        await state.clear()


@router.message(FulfillmentState.waiting_for_config)
async def invalid_config(message: Message):
    if is_admin(message.from_user.id):
        await message.answer("کانفیگ را به‌صورت پیام متنی ارسال کنید.")


@router.message(F.text, ~F.text.startswith("/"))
async def resume_config_delivery(message: Message, bot: Bot):
    """Resume config delivery after a restart, without blocking public handlers."""
    if not is_admin(message.from_user.id):
        raise SkipHandler

    order_id = await get_active_fulfillment_order_id()

    if order_id is None:
        raise SkipHandler

    await deliver_config(message, bot, order_id)


@router.callback_query(F.data.regexp(r"^reject_order_\d+$"))
async def reject_order(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        await callback.answer("Access denied", show_alert=True)
        return

    order_id = int(callback.data.split("_")[-1])
    async with async_session() as session:
        order = (await session.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
        if order is None:
            await callback.answer("Order not found.", show_alert=True)
            return
        if order.status != OrderStatus.WAITING_REVIEW.value:
            await callback.answer("این سفارش قبلاً بررسی شده است.", show_alert=True)
            return
        await session.refresh(order, attribute_names=["user"])
        order.status = OrderStatus.CANCELED.value
        await session.commit()

    await callback.message.edit_caption(
        caption=(callback.message.caption or "") + "\n\n❌ پرداخت رد شد.",
        reply_markup=None,
    )
    await bot.send_message(order.user.telegram_id, "❌ پرداخت تایید نشد. لطفاً با پشتیبانی تماس بگیرید.")
    await callback.answer("سفارش رد شد.")

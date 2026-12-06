from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def admin_panel_keyboard(labels: dict[str, str]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_plans"],
                    callback_data="admin_plans",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_payment"],
                    callback_data="admin_payment",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_content"],
                    callback_data="admin_content",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_orders"],
                    callback_data="admin_orders",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_users"],
                    callback_data="admin_users",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_stats"],
                    callback_data="admin_stats",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_broadcast"],
                    callback_data="admin_broadcast",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_coupons"],
                    callback_data="admin_coupons",
                )
            ],
            [InlineKeyboardButton(text=labels["ui_admin_servers"], callback_data="admin_servers")],
            [InlineKeyboardButton(text=labels["ui_admin_menu"], callback_data="admin_menu")],
            [
                InlineKeyboardButton(
                    text=labels["ui_admin_buttons"],
                    callback_data="admin_buttons",
                )
            ],
        ]
    )


def back_to_admin_keyboard(language: str = "fa") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")]
        ]
    )


def cancel_admin_keyboard(language: str = "fa") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✖️ Cancel and return" if language == "en" else "✖️ لغو و بازگشت", callback_data="admin_cancel_flow")]
        ]
    )


def payment_settings_keyboard(language: str = "fa") -> InlineKeyboardMarkup:
    labels = (
        ("💳 Card number", "👤 Account holder", "🏦 Bank", "🔖 Payment reference", "💬 Support", "◀️ Back to admin")
        if language == "en"
        else ("💳 شماره کارت", "👤 نام صاحب حساب", "🏦 بانک", "🔖 شناسه پرداخت", "💬 پشتیبانی", "◀️ بازگشت به پنل")
    )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=labels[0], callback_data="admin_setting_payment_card")],
            [InlineKeyboardButton(text=labels[1], callback_data="admin_setting_card_owner")],
            [InlineKeyboardButton(text=labels[2], callback_data="admin_setting_payment_bank")],
            [InlineKeyboardButton(text=labels[3], callback_data="admin_setting_payment_reference")],
            [InlineKeyboardButton(text=labels[4], callback_data="admin_setting_support_username")],
            [InlineKeyboardButton(text=labels[5], callback_data="admin_home")],
        ]
    )


CONTENT_SETTING_LABELS = {
    "content_welcome": "👋 پیام خوش‌آمد",
    "content_blocked": "⛔ پیام مسدودی",
    "content_servers": "🌍 متن سرورها",
    "content_guides_menu": "📖 منوی آموزش",
    "content_guide_android": "🤖 آموزش اندروید",
    "content_guide_ios": "🍎 آموزش iPhone/iPad",
    "content_guide_windows": "🪟 آموزش ویندوز",
    "content_guide_macos": "💻 آموزش مک",
    "content_guide_linux": "🐧 آموزش لینوکس",
    "content_support": "📞 متن پشتیبانی",
    "content_choose_plan": "🛒 متن خرید و پلن‌ها",
    "content_coupons": "🎟 متن‌های تخفیف",
    "content_payment": "💳 متن‌های پرداخت",
}

CONTENT_SETTING_LABELS_EN = {
    "content_welcome": "👋 Welcome message",
    "content_blocked": "⛔ Blocked message",
    "content_servers": "🌍 Servers text",
    "content_guides_menu": "📖 Guides menu",
    "content_guide_android": "🤖 Android guide",
    "content_guide_ios": "🍎 iPhone/iPad guide",
    "content_guide_windows": "🪟 Windows guide",
    "content_guide_macos": "💻 macOS guide",
    "content_guide_linux": "🐧 Linux guide",
    "content_support": "📞 Support text",
    "content_choose_plan": "🛒 Purchase and plans text",
    "content_coupons": "🎟 Discount texts",
    "content_payment": "💳 Payment texts",
}


def content_settings_keyboard(language: str = "fa") -> InlineKeyboardMarkup:
    labels = CONTENT_SETTING_LABELS_EN if language == "en" else CONTENT_SETTING_LABELS
    back = "◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=labels["content_welcome"], callback_data="admin_setting_content_welcome")],
            [InlineKeyboardButton(text=labels["content_blocked"], callback_data="admin_setting_content_blocked")],
            [InlineKeyboardButton(text=labels["content_servers"], callback_data="admin_setting_content_servers")],
            [InlineKeyboardButton(text=labels["content_guides_menu"], callback_data="admin_setting_content_guides_menu")],
            [InlineKeyboardButton(text=labels["content_guide_android"], callback_data="admin_setting_content_guide_android")],
            [InlineKeyboardButton(text=labels["content_guide_ios"], callback_data="admin_setting_content_guide_ios")],
            [InlineKeyboardButton(text=labels["content_guide_windows"], callback_data="admin_setting_content_guide_windows")],
            [InlineKeyboardButton(text=labels["content_guide_macos"], callback_data="admin_setting_content_guide_macos")],
            [InlineKeyboardButton(text=labels["content_guide_linux"], callback_data="admin_setting_content_guide_linux")],
            [InlineKeyboardButton(text=labels["content_support"], callback_data="admin_setting_content_support")],
            [InlineKeyboardButton(text=labels["content_choose_plan"], callback_data="admin_setting_content_choose_plan")],
            [InlineKeyboardButton(text=labels["content_coupons"], callback_data="admin_content_coupons")],
            [InlineKeyboardButton(text=labels["content_payment"], callback_data="admin_content_payment")],
            [InlineKeyboardButton(text=back, callback_data="admin_home")],
        ]
    )


def content_group_keyboard(keys: tuple[str, ...], language: str = "fa") -> InlineKeyboardMarkup:
    labels = {
        "content_support_unavailable": "پشتیبانی تنظیم نشده",
        "content_no_plans": "پلنی موجود نیست",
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
    }
    labels_en = {
        "content_support_unavailable": "Support not configured", "content_no_plans": "No plans available",
        "content_coupon_prompt": "Coupon code prompt", "content_coupon_cancelled": "Coupon cancelled",
        "content_coupon_invalid": "Invalid coupon", "content_coupon_applied": "Coupon applied",
        "content_coupon_active": "Active coupon display", "content_coupon_expired": "Coupon expired",
        "content_payment_unavailable": "Payments unavailable", "content_payment_details_missing": "Card details missing",
        "content_order_created": "Order created", "content_order_failed": "Order creation failed",
        "content_receipt_cancelled": "Receipt upload cancelled", "content_receipt_unavailable": "Receipt unavailable",
        "content_receipt_forward_failed": "Receipt forwarding failed", "content_receipt_received": "Receipt received",
        "content_order_not_found": "Order not found", "content_receipt_image_only": "Receipt image prompt",
    }
    selected_labels = labels_en if language == "en" else labels
    builder = InlineKeyboardBuilder()
    for key in keys:
        builder.button(text=selected_labels[key], callback_data=f"admin_setting_{key}")
    builder.button(text="◀️ Back to texts" if language == "en" else "◀️ بازگشت به متن‌ها", callback_data="admin_content")
    builder.adjust(1)
    return builder.as_markup()


def button_settings_keyboard(labels: dict[str, str], language: str = "fa") -> InlineKeyboardMarkup:
    keys = (
        "ui_public_buy", "ui_public_servers", "ui_public_guides", "ui_public_support",
        "ui_coupon_enter", "ui_guide_android", "ui_guide_ios", "ui_guide_windows",
        "ui_guide_macos", "ui_guide_linux", "ui_support_contact",
        "ui_admin_plans", "ui_admin_payment", "ui_admin_content", "ui_admin_orders",
        "ui_admin_users", "ui_admin_stats", "ui_admin_broadcast", "ui_admin_coupons",
        "ui_admin_buttons",
    )
    builder = InlineKeyboardBuilder()
    for key in keys:
        builder.button(text=labels[key], callback_data=f"admin_setting_{key}")
    builder.button(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def language_choice_keyboard(key: str, allow_english: bool = True, language: str = "fa") -> InlineKeyboardMarkup:
    persian_text = "🇮🇷 Edit Persian" if language == "en" else "🇮🇷 ویرایش فارسی"
    back = "◀️ Back to texts" if language == "en" else "◀️ بازگشت به متن‌ها"
    reset_fa = "♻️ Restore Persian default" if language == "en" else "♻️ بازگردانی فارسی به پیش‌فرض"
    reset_en = "♻️ Restore English default" if language == "en" else "♻️ بازگردانی انگلیسی به پیش‌فرض"
    rows = [[InlineKeyboardButton(text=persian_text, callback_data=f"admin_setting_language_fa_{key}")]]
    rows.append([InlineKeyboardButton(text=reset_fa, callback_data=f"admin_reset_setting_fa_{key}")])
    if allow_english:
        rows.append([InlineKeyboardButton(text="🇬🇧 Edit English", callback_data=f"admin_setting_language_en_{key}")])
        rows.append([InlineKeyboardButton(text=reset_en, callback_data=f"admin_reset_setting_en_{key}")])
    rows.append([InlineKeyboardButton(text=back, callback_data="admin_content")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def public_options_keyboard(labels: dict[str, str], enabled: dict[str, bool], language: str = "fa") -> InlineKeyboardMarkup:
    option_keys = (
        "ui_public_buy", "ui_public_servers", "ui_public_guides", "ui_public_support",
        "ui_guide_android", "ui_guide_ios", "ui_guide_windows", "ui_guide_macos", "ui_guide_linux",
    )
    builder = InlineKeyboardBuilder()
    for key in option_keys:
        status = "✅" if enabled.get(key, True) else "⛔️"
        builder.button(text=f"{status} {labels[key]}", callback_data=f"admin_menu_toggle_{key}")
    builder.button(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def coupons_keyboard(coupons, language: str = "fa") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Add discount code" if language == "en" else "➕ افزودن کد تخفیف", callback_data="coupon_add")
    for coupon in coupons:
        status = "✅" if coupon.is_active else "⛔️"
        kind = "%" if coupon.discount_type == "percent" else ("tomans" if language == "en" else "تومان")
        limit = str(coupon.max_uses) if coupon.max_uses is not None else "∞"
        builder.button(
            text=f"{status} {coupon.code} — {coupon.value}{kind} ({coupon.uses_count}/{limit})",
            callback_data=f"coupon_toggle_{coupon.id}",
        )
    builder.button(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def users_keyboard(users, language: str = "fa") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for user in users:
        username = f"@{user.username}" if user.username else ("No username" if language == "en" else "بدون نام کاربری")
        status = "🚫" if user.is_blocked else "✅"
        builder.button(
            text=f"{status} {user.telegram_id} — {username}",
            callback_data=f"admin_user_{user.id}",
        )
    builder.button(text="🔎 Search users" if language == "en" else "🔎 جستجوی کاربر", callback_data="admin_users_search")
    builder.button(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def user_details_keyboard(user_id: int, is_blocked: bool, language: str = "fa") -> InlineKeyboardMarkup:
    action_text = ("✅ Unblock" if is_blocked else "🚫 Block") if language == "en" else ("✅ آزاد کردن" if is_blocked else "🚫 مسدود کردن")
    action = "unblock" if is_blocked else "block"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=action_text, callback_data=f"admin_user_{action}_{user_id}")],
            [InlineKeyboardButton(text="🧾 Purchase history" if language == "en" else "🧾 سوابق خرید", callback_data=f"admin_user_orders_{user_id}")],
            [InlineKeyboardButton(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")],
        ]
    )


def orders_keyboard(orders, language: str = "fa") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for order in orders:
        builder.button(
            text=f"#{order.id} — {order.plan.name} — {order.price:,} {'tomans' if language == 'en' else 'تومان'}",
            callback_data=f"admin_order_{order.id}",
        )
    builder.button(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def plans_management_keyboard(language: str = "fa"):
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Add plan" if language == "en" else "➕ افزودن پلن", callback_data="plan_add")
    builder.button(text="📋 Plan list" if language == "en" else "📋 فهرست پلن‌ها", callback_data="plan_list")
    builder.button(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def servers_keyboard(servers, language: str = "fa") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Add server" if language == "en" else "➕ افزودن سرور", callback_data="server_add")
    for server in servers:
        state = "✅" if server.is_active else "⛔️"
        capacity = str(server.max_accounts) if server.max_accounts is not None else "∞"
        builder.button(
            text=f"{state} {server.name} — {server.location or '—'} ({capacity})",
            callback_data="admin_servers",
        )
    builder.button(text="◀️ Back to admin" if language == "en" else "◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def plan_list_keyboard(plans):
    builder = InlineKeyboardBuilder()
    for plan in plans:
        status = "✅" if plan.is_active else "⛔️"
        builder.button(
            text=f"{status} {plan.name} — {plan.price:,} تومان",
            callback_data=f"plan_open_{plan.id}",
        )
    builder.button(text="➕ افزودن پلن", callback_data="plan_add")
    builder.button(text="◀️ بازگشت به پنل", callback_data="admin_home")
    builder.adjust(1)
    return builder.as_markup()


def plan_details_keyboard(plan_id: int, is_active: bool):
    builder = InlineKeyboardBuilder()
    for field, label in (
        ("name", "✏️ نام"),
        ("price", "💰 قیمت"),
        ("duration", "📅 مدت"),
        ("traffic", "📶 حجم"),
        ("description", "📝 توضیحات"),
    ):
        builder.button(text=label, callback_data=f"plan_edit_{plan_id}_{field}")
    toggle_label = "⛔️ غیرفعال‌کردن" if is_active else "✅ فعال‌کردن"
    builder.button(text=toggle_label, callback_data=f"plan_toggle_{plan_id}")
    builder.button(text="🗑 حذف", callback_data=f"plan_delete_{plan_id}")
    builder.button(text="◀️ بازگشت", callback_data="plan_list")
    builder.adjust(2, 2, 1, 1, 1)
    return builder.as_markup()


def confirm_plan_deletion_keyboard(plan_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🗑 بله، حذف شود", callback_data=f"plan_delete_confirm_{plan_id}")],
            [InlineKeyboardButton(text="◀️ انصراف", callback_data=f"plan_open_{plan_id}")],
        ]
    )


async def receipt_review_keyboard(order_id: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ تایید", callback_data=f"approve_order_{order_id}")
    builder.button(text="❌ رد", callback_data=f"reject_order_{order_id}")
    builder.adjust(2)
    return builder.as_markup()

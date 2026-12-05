import re

from database.models import Plan
from db import async_session
from sqlalchemy import select
from services.plan_duration import format_duration


CONTENT_DEFAULTS = {
    "content_welcome": (
        "از منوی زیر یک گزینه را انتخاب کن:"
    ),
    "content_blocked": "⛔ حساب شما مسدود شده است. برای پیگیری با پشتیبانی تماس بگیرید.",
    "content_servers": (
        "🌍 سرورها\n\n"
        "🇩🇪 آلمان — اتصال پایدار برای استفاده روزمره\n"
        "🇫🇮 فنلاند — مناسب وب‌گردی و پیام‌رسان‌ها\n"
        "🇹🇷 ترکیه — گزینه‌ای نزدیک‌تر برای تأخیر کمتر\n\n"
        "انتخاب سرور پس از دریافت کانفیگ امکان‌پذیر است. "
        "برای وضعیت لحظه‌ای یا پیشنهاد مناسب، با پشتیبانی تماس بگیرید."
    ),
    "content_guide_android": (
        "🤖 آموزش اتصال در اندروید\n\n"
        "1. اپلیکیشن پیشنهادی سرویس را از فروشگاه معتبر نصب کنید.\n"
        "2. کانفیگ یا لینک اشتراک دریافتی را کپی کنید.\n"
        "3. در برنامه گزینه Import/Add را بزنید و لینک را وارد کنید.\n"
        "4. سرور را انتخاب کنید و روی Connect بزنید.\n\n"
        "در صورت خطا، تصویر خطا را برای پشتیبانی ارسال کنید."
    ),
    "content_guide_ios": (
        "🍎 آموزش اتصال در آیفون و آیپد\n\n"
        "1. اپلیکیشن سازگار با کانفیگ دریافتی را از App Store نصب کنید.\n"
        "2. لینک اشتراک یا کانفیگ را کپی کنید.\n"
        "3. در برنامه، Add/Import from clipboard را انتخاب کنید.\n"
        "4. اجازه افزودن VPN را تأیید و سپس Connect را لمس کنید.\n\n"
        "اگر اجازه VPN نمایش داده نشد، تنظیمات دستگاه را بررسی کنید."
    ),
    "content_guide_windows": (
        "🪟 آموزش اتصال در ویندوز\n\n"
        "1. نرم‌افزار سازگار با کانفیگ دریافتی را نصب کنید.\n"
        "2. لینک یا فایل کانفیگ را در برنامه Import کنید.\n"
        "3. یک سرور انتخاب کنید و Connect را بزنید.\n"
        "4. پس از اتصال، با باز کردن یک وب‌سایت اتصال را بررسی کنید.\n\n"
        "اگر آنتی‌ویروس برنامه را مسدود کرد، از پشتیبانی راهنمایی بگیرید."
    ),
    "content_guide_macos": (
        "💻 آموزش اتصال در مک\n\n"
        "1. برنامه سازگار با کانفیگ را نصب کنید.\n"
        "2. لینک اشتراک یا کانفیگ را Import کنید.\n"
        "3. در صورت درخواست macOS، مجوز VPN را تأیید کنید.\n"
        "4. سرور را انتخاب و Connect را بزنید.\n\n"
        "برای خطاهای مجوز، بخش VPN در تنظیمات macOS را بررسی کنید."
    ),
    "content_guide_linux": (
        "🐧 آموزش اتصال در لینوکس\n\n"
        "1. برنامهٔ سازگار با کانفیگ دریافتی را از منبع معتبر نصب کنید.\n"
        "2. لینک اشتراک یا فایل کانفیگ را در برنامه Import کنید.\n"
        "3. سرور را انتخاب و Connect را بزنید.\n"
        "4. با بازکردن یک وب‌سایت، اتصال را بررسی کنید.\n\n"
        "اگر به مجوز یا وابستگی سیستمی نیاز بود، از پشتیبانی راهنمایی بگیرید."
    ),
    "content_guides_menu": "📖 آموزش اتصال\n\nدستگاه خود را انتخاب کنید:",
    "content_support": (
        "📞 پشتیبانی\n\n"
        "برای پیگیری سفارش، مشکل اتصال یا پرسش‌های پیش از خرید، پیام بدهید."
    ),
    "content_support_unavailable": "اطلاعات پشتیبانی هنوز تنظیم نشده است. لطفاً بعداً دوباره تلاش کنید.",
    "content_no_plans": "در حال حاضر هیچ پلنی فعال نیست.",
    "content_choose_plan": "🛒 پلن موردنظر خود را انتخاب کنید:\n\n{plans}{coupon_note}",
    "content_coupon_prompt": "کد تخفیف را بفرستید، یا «cancel» برای انصراف.",
    "content_coupon_cancelled": "✅ واردکردن کد تخفیف لغو شد.",
    "content_coupon_invalid": "❌ کد تخفیف معتبر نیست یا ظرفیت آن تمام شده است.",
    "content_coupon_applied": "✅ کد «{code}» اعمال شد.",
    "content_coupon_active": "\n\n🎟 کد تخفیف فعال: {code}",
    "content_coupon_expired": "\n\n⚠️ کد تخفیف دیگر معتبر نیست.",
    "content_payment_unavailable": (
        "⚠️ پرداخت آنلاین فعلاً آماده نیست. لطفاً بعداً دوباره تلاش کنید یا با پشتیبانی تماس بگیرید."
    ),
    "content_order_failed": "❌ خطایی در ثبت سفارش رخ داد. لطفاً دوباره تلاش کنید.",
    "content_payment_details_missing": "⚠️ اطلاعات کارت پرداخت هنوز تنظیم نشده است.\n\n",
    "content_order_created": (
        "✅ سفارش شما ثبت شد.\n\n"
        "🆔 شماره سفارش: #{order_id}\n"
        "📦 پلن: {plan_name}\n"
        "💰 مبلغ قابل پرداخت: {price} تومان\n"
        "🎟 تخفیف: {discount} تومان\n\n"
        "{payment_details}"
        "پس از پرداخت، تصویر رسید را ارسال کنید."
    ),
    "content_receipt_cancelled": "✅ ارسال رسید لغو شد. می‌توانید دوباره از بخش خرید اقدام کنید.",
    "content_receipt_unavailable": "❌ این سفارش دیگر آمادهٔ دریافت رسید نیست. لطفاً وضعیت سفارش را بررسی کنید.",
    "content_receipt_forward_failed": "❌ ارسال رسید برای پشتیبانی ناموفق بود. لطفاً چند لحظه دیگر دوباره تلاش کنید.",
    "content_receipt_received": "✅ رسید شما دریافت شد.\n\nدر حال بررسی توسط پشتیبانی است.",
    "content_order_not_found": "❌ سفارش پیدا نشد. لطفاً دوباره از بخش خرید اقدام کنید.",
    "content_receipt_image_only": "❌ لطفاً فقط تصویر رسید پرداخت را ارسال کنید.",
}

# Public English copy is kept in source instead of the Persian administrator
# settings table.  The latter remains backwards compatible for existing
# deployments and continues to be the source of truth for Persian copy.
ENGLISH_CONTENT_DEFAULTS = {
    "content_welcome": "Welcome to VPNifi.\n\nChoose an option from the menu below:",
    "content_blocked": "⛔ Your account is blocked. Please contact support.",
    "content_servers": "🌍 Servers\n\n🇩🇪 Germany — reliable for everyday use\n🇫🇮 Finland — suited to browsing and messaging\n🇹🇷 Türkiye — a closer option for lower latency\n\nYou can choose a server after receiving your configuration. Contact support for live availability or a recommendation.",
    "content_guide_android": "🤖 Android connection guide\n\n1. Install the recommended app from a trusted store.\n2. Copy the received configuration or subscription link.\n3. Choose Import/Add in the app and enter the link.\n4. Select a server and tap Connect.\n\nSend support a screenshot if you see an error.",
    "content_guide_ios": "🍎 iPhone and iPad connection guide\n\n1. Install an app compatible with your configuration from the App Store.\n2. Copy the subscription link or configuration.\n3. Choose Add/Import from clipboard in the app.\n4. Approve adding the VPN, then tap Connect.\n\nCheck your device settings if the VPN permission does not appear.",
    "content_guide_windows": "🪟 Windows connection guide\n\n1. Install software compatible with your configuration.\n2. Import the configuration link or file.\n3. Select a server and click Connect.\n4. Open a website to confirm the connection.\n\nContact support if antivirus software blocks the app.",
    "content_guide_macos": "💻 macOS connection guide\n\n1. Install an app compatible with your configuration.\n2. Import the subscription link or configuration.\n3. Approve the VPN permission when macOS requests it.\n4. Select a server and click Connect.\n\nFor permission errors, check the VPN section in macOS Settings.",
    "content_guide_linux": "🐧 Linux connection guide\n\n1. Install an app compatible with your configuration from a trusted source.\n2. Import the subscription link or configuration file.\n3. Select a server and click Connect.\n4. Open a website to confirm the connection.\n\nContact support if your distribution requires an additional permission or dependency.",
    "content_guides_menu": "📖 Connection guides\n\nChoose your device:",
    "content_support": "📞 Support\n\nMessage us for order follow-up, connection issues, or pre-purchase questions.",
    "content_support_unavailable": "Support details have not been configured yet. Please try again later.",
    "content_no_plans": "There are no active plans at the moment.",
    "content_choose_plan": "🛒 Choose a plan:\n\n{plans}{coupon_note}",
    "content_coupon_prompt": "Send your discount code, or type “cancel” to stop.",
    "content_coupon_cancelled": "✅ Discount-code entry cancelled.",
    "content_coupon_invalid": "❌ This discount code is invalid or has reached its limit.",
    "content_coupon_applied": "✅ Discount code “{code}” applied.",
    "content_coupon_active": "\n\n🎟 Active discount code: {code}",
    "content_coupon_expired": "\n\n⚠️ This discount code is no longer valid.",
    "content_payment_unavailable": "⚠️ Payments are not configured yet. Please try again later or contact support.",
    "content_order_failed": "❌ We could not create your order. Please try again.",
    "content_payment_details_missing": "⚠️ Payment-card details have not been configured yet.\n\n",
    "content_order_created": "✅ Your order has been created.\n\n🆔 Order: #{order_id}\n📦 Plan: {plan_name}\n💰 Amount due: {price} toman\n🎟 Discount: {discount} toman\n\n{payment_details}Send a photo of your payment receipt after paying.",
    "content_receipt_cancelled": "✅ Receipt upload cancelled. You can start again from the purchase section.",
    "content_receipt_unavailable": "❌ This order can no longer receive a receipt. Please check its status.",
    "content_receipt_forward_failed": "❌ We could not send your receipt to support. Please try again shortly.",
    "content_receipt_received": "✅ Your receipt has been received.\n\nSupport is reviewing it.",
    "content_order_not_found": "❌ Order not found. Please try again.",
    "content_receipt_image_only": "❌ Please send only an image of the payment receipt.",
}

GUIDE_CONTENT_KEYS = {
    "android": "content_guide_android",
    "ios": "content_guide_ios",
    "windows": "content_guide_windows",
    "macos": "content_guide_macos",
    "linux": "content_guide_linux",
}


def render_content(template: str, **values: object) -> str:
    """Replace known placeholders without breaking text that contains braces."""
    return re.sub(
        r"\{([a-z_]+)\}",
        lambda match: str(values.get(match.group(1), match.group(0))),
        template,
    )


async def get_active_plans() -> list[Plan]:
    async with async_session() as session:
        return list(
            (
                await session.execute(
                    select(Plan)
                    .where(Plan.is_active.is_(True), Plan.is_deleted.is_(False))
                    .order_by(Plan.price)
                )
            ).scalars()
        )


def format_tariffs(plans: list[Plan]) -> str:
    details = []
    for plan in plans:
        description = f"\n📝 {plan.description}" if plan.description else ""
        details.append(
            f"📦 {plan.name}\n"
            f"💰 {plan.price:,} تومان | 📅 {format_duration(plan.duration, plan.duration_unit)} | 📶 {plan.traffic}"
            f"{description}"
        )
    return "💎 تعرفه‌ها\n\n" + "\n\n".join(details)

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from datetime import datetime, timedelta
import config
import db

# ===============================
# تابع شروع ربات
# ===============================


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db.init_db()
    keyboard = [[InlineKeyboardButton(name, callback_data=f"ch_{name}")]
                for name in config.CHANNELS.keys()]
    await update.message.reply_text(
        "👋 به ربات اشتراک کانال خوش آمدید.\n\nیکی از کانال‌ها را انتخاب کنید:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ===============================
# انتخاب کانال
# ===============================


async def choose_plan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    channel_name = query.data.replace("ch_", "")
    context.user_data["channel"] = channel_name
    keyboard = [[InlineKeyboardButton(plan, callback_data=f"pl_{plan}")]
                for plan in config.PRICES.keys()]
    await query.edit_message_text(
        f"📋 پلن اشتراک برای {channel_name} را انتخاب کنید:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ===============================
# انتخاب پلن و توضیح پرداخت
# ===============================


async def ask_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    plan = query.data.replace("pl_", "")
    context.user_data["plan"] = plan
    price = config.PRICES[plan]
    channel = context.user_data["channel"]

    text = f"""🧾 جزئیات خرید:
کانال: {channel}
پلن: {plan}
مبلغ: {price} تومان

💳 لطفاً مبلغ را پرداخت کرده و رسید را به همین چت ارسال کنید (عکس یا فایل رسید).

پس از تأیید، لینک عضویت اختصاصی برای شما ارسال می‌شود.
"""
    await query.edit_message_text(text)

# ===============================
# کاربر رسید ارسال می‌کند → برای ادمین
# ===============================


async def check_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    caption = f"درخواست بررسی پرداخت از {user.mention_html()} (ID: {user.id})"
    if update.message.caption:
        caption += f"\nتوضیح کاربر: {update.message.caption}"

    # ارسال برای ادمین بسته به نوع فایل
    if update.message.photo:
        file_id = update.message.photo[-1].file_id
        await context.bot.send_photo(chat_id=config.ADMIN_ID, photo=file_id, caption=caption, parse_mode="HTML")
    elif update.message.document:
        file_id = update.message.document.file_id
        await context.bot.send_document(chat_id=config.ADMIN_ID, document=file_id, caption=caption, parse_mode="HTML")
    else:
        await context.bot.send_message(chat_id=config.ADMIN_ID, text=caption, parse_mode="HTML")

    await update.message.reply_text("✅ رسید شما برای بررسی ارسال شد.\nلطفاً منتظر تأیید بمانید.")

# ===============================
# ادمین تأیید می‌کند → لینک عضویت می‌سازد
# ===============================


async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != config.ADMIN_ID:
        await update.message.reply_text("⛔ شما ادمین نیستید.")
        return

    args = context.args
    if not args:
        await update.message.reply_text("استفاده: /approve <user_id>")
        return

    try:
        user_id = int(args[0])
    except ValueError:
        await update.message.reply_text("آی‌دی کاربر نامعتبر است.")
        return

    # برای نمونه، کانال اول را انتخاب می‌کنیم (در نسخه بعد از دیتابیس می‌گیریم)
    channel = list(config.CHANNELS.values())[0]
    try:
        link = await context.bot.create_chat_invite_link(chat_id=channel, expire_date=datetime.utcnow() + timedelta(days=1))
        await context.bot.send_message(
            chat_id=user_id,
            text=f"✅ اشتراک شما تایید شد.\n\n📎 لینک عضویت (تا ۲۴ ساعت معتبر):\n{link.invite_link}"
        )
        await update.message.reply_text("✅ لینک برای کاربر ارسال شد.")
    except Exception as e:
        await update.message.reply_text(f"❌ خطا در ساخت لینک: {e}")

# ===============================
# اجرای ربات
# ===============================


def main():
    db.init_db()
    app = Application.builder().token(config.BOT_TOKEN).build()

    # هَندلرها
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("approve", approve))
    app.add_handler(CallbackQueryHandler(choose_plan, pattern="^ch_"))
    app.add_handler(CallbackQueryHandler(ask_payment, pattern="^pl_"))

    # 🖼️ دریافت رسید (عکس یا فایل)
    app.add_handler(MessageHandler(
        filters.PHOTO | filters.ATTACHMENT, check_payment))

    print("ربات در حال اجراست...")
    app.run_polling()


if __name__ == "__main__":
    main()

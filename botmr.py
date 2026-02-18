from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
import asyncio

TOKEN = "8388359542:AAGiJiXBiRZJ_O8pradNTabdL2n79TMPWUk"
GROUP_ID = -1003729003215
ADMIN_ID = 8313266544  # твой Telegram ID


# 🔹 Клавиатура
def confirm_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("📢 Опубликовать", callback_data="publish"),
            InlineKeyboardButton("✏ Редактировать", callback_data="edit")
        ],
        [
            InlineKeyboardButton("⏳ Отложить 60 сек", callback_data="delay"),
            InlineKeyboardButton("❌ Отмена", callback_data="cancel")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


# 🔹 Проверка админа
def is_admin(user_id):
    return user_id == ADMIN_ID


# 🔹 Старт
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    await update.message.reply_text("Отправь текст или фото для публикации.")


# 🔹 Получаем текст
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    if context.user_data.get("editing"):
        context.user_data["text"] = update.message.text
        context.user_data["editing"] = False
    else:
        context.user_data["text"] = update.message.text

    await update.message.reply_text(
        "Что делаем?",
        reply_markup=confirm_keyboard()
    )


# 🔹 Получаем фото
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    context.user_data["photo"] = update.message.photo[-1].file_id
    context.user_data["caption"] = update.message.caption

    await update.message.reply_text(
        "Что делаем?",
        reply_markup=confirm_keyboard()
    )


# 🔹 Кнопки
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    # ❌ Отмена
    if data == "cancel":
        context.user_data.clear()
        await query.edit_message_text("❌ Отменено.")
        return

    # ✏ Редактирование
    if data == "edit":
        context.user_data["editing"] = True
        await query.edit_message_text("✏ Отправь новый текст.")
        return

    # 📢 Публикация
    if data == "publish":
        await publish_post(context)
        context.user_data.clear()
        await query.edit_message_text("✅ Опубликовано!")
        return

    # ⏳ Отложенная публикация
    if data == "delay":
        await query.edit_message_text("⏳ Опубликую через 60 секунд...")
        await asyncio.sleep(60)
        await publish_post(context)
        context.user_data.clear()
        return


# 🔹 Функция публикации
async def publish_post(context):
    if "text" in context.user_data:
        await context.bot.send_message(
            chat_id=GROUP_ID,
            text=context.user_data["text"]
        )

    elif "photo" in context.user_data:
        await context.bot.send_photo(
            chat_id=GROUP_ID,
            photo=context.user_data["photo"],
            caption=context.user_data.get("caption")
        )


# 🔹 Запуск
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.add_handler(CallbackQueryHandler(buttons))

print("Бот запущен...")
app.run_polling()

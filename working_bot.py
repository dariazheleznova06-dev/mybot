# working_bot.py - исправленный бот
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "8666292313:AAGkNzGYsT510RGtwbA_urskFnEsU3dIhnY"

# Включаем логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ============================================
# ОБРАБОТЧИКИ
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    print(f"✅ /start от {user.id} - {user.first_name}")
    
    keyboard = [
        [InlineKeyboardButton("🎲 Задание", callback_data="task")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"✨ Привет, {user.first_name}! ✨\n\n"
        f"Это бот для пар. Нажми кнопку 'Задание' чтобы начать!",
        reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help"""
    print(f"✅ /help от {update.effective_user.id}")
    await update.message.reply_text(
        "📖 Помощь:\n"
        "/start - начать работу\n"
        "/help - эта справка\n\n"
        "Используй кнопки для навигации!"
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатий кнопок"""
    query = update.callback_query
    await query.answer()
    
    print(f"✅ Нажата кнопка: {query.data} от {query.from_user.id}")
    
    if query.data == "task":
        await query.edit_message_text(
            "📌 Выбери категорию задания:\n\n"
            "Скоро здесь будут задания!\n"
            "А пока просто тестовая кнопка."
        )
    elif query.data == "help":
        await query.edit_message_text(
            "ℹ️ Помощь:\n\n"
            "Это тестовый бот.\n"
            "Если ты видишь это сообщение - бот работает!"
        )

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ответ на любое сообщение"""
    user = update.effective_user
    text = update.message.text
    print(f"✅ Сообщение от {user.id}: {text}")
    
    await update.message.reply_text(
        f"📝 Я получил твое сообщение: '{text}'\n\n"
        f"Нажми /start для главного меню!"
    )

# ============================================
# ЗАПУСК
# ============================================

def main():
    print("=" * 50)
    print("🚀 ЗАПУСК РАБОЧЕГО БОТА")
    print("=" * 50)
    
    # Создаем приложение
    app = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    
    print("✅ Бот запущен!")
    print("📱 Напиши /start в Telegram")
    print("💡 Нажми Ctrl+C для остановки")
    print("=" * 50)
    
    # Запускаем
    app.run_polling()

if __name__ == "__main__":
    main()
# test_bot.py
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8666292313:AAGkNzGYsT510RGtwbA_urskFnEsU3dIhnY"

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ответ на команду /start"""
    user = update.effective_user
    print(f"✅ Получена команда /start от {user.id} ({user.first_name})")
    await update.message.reply_text(
        f"✅ Привет, {user.first_name}! Бот работает!\n\n"
        f"Твой ID: {user.id}\n"
        f"Напиши любое сообщение - я отвечу."
    )

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ответ на любое сообщение"""
    user = update.effective_user
    text = update.message.text
    print(f"✅ Получено сообщение от {user.id}: {text}")
    await update.message.reply_text(f"📝 Ты написал(а): {text}")

def main():
    print("=" * 50)
    print("🚀 ТЕСТОВЫЙ БОТ ЗАПУСКАЕТСЯ...")
    print("=" * 50)
    
    # Создаем приложение
    application = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    
    print("📱 Бот запущен! Напишите /start в Telegram")
    print("💡 Нажмите Ctrl+C для остановки")
    print("=" * 50)
    
    # Запускаем бота
    application.run_polling()

if __name__ == "__main__":
    main()
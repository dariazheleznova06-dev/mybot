# debug_bot.py - бот с подробным логированием
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import logging

TOKEN = "8666292313:AAGkNzGYsT510RGtwbA_urskFnEsU3dIhnY"

# Включаем ВСЕ логи
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.DEBUG  # Максимальный уровень логирования
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    print(f"\n{'='*50}")
    print(f"✅ ПОЛУЧЕНА КОМАНДА /start")
    print(f"   От пользователя: {user.id} - {user.first_name}")
    print(f"   Username: @{user.username}")
    print(f"{'='*50}\n")
    
    await update.message.reply_text(
        f"✅ Привет, {user.first_name}!\n\n"
        f"Твой ID: {user.id}\n\n"
        f"Бот работает и видит твои сообщения!"
    )

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Любое текстовое сообщение"""
    user = update.effective_user
    text = update.message.text
    
    print(f"\n{'='*50}")
    print(f"📨 ПОЛУЧЕНО СООБЩЕНИЕ")
    print(f"   От: {user.id} - {user.first_name}")
    print(f"   Текст: {text}")
    print(f"{'='*50}\n")
    
    await update.message.reply_text(
        f"📝 Получено: '{text}'\n\n"
        f"Бот работает! Твой ID: {user.id}"
    )

def main():
    print("\n" + "="*50)
    print("🚀 ЗАПУСК ДЕБАГ БОТА")
    print("="*50)
    print("📱 Напиши /start в Telegram")
    print("💡 Нажми Ctrl+C для остановки")
    print("="*50 + "\n")
    
    # Создаем приложение
    app = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    
    # Запускаем
    app.run_polling()

if __name__ == "__main__":
    main()
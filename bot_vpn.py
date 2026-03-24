# ============================================
# BOT_VPN.PY - БОТ С VPN НАСТРОЙКАМИ
# ============================================
# Используйте этот файл, если у вас включен VPN
# ============================================

import logging
import asyncio
import socket
import socks
import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from telegram.request import HTTPXRequest

from config import TOKEN, BOT_NAME
from database import Database
from tasks import get_all_tasks, get_random_task, CATEGORIES

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация базы данных
db = Database()

# ============================================
# НАСТРОЙКА ДЛЯ VPN (Streisand / Stretten)
# ============================================

# Способ 1: Если VPN включен на компьютере - настройки не нужны
# Способ 2: Если нужно использовать SOCKS5 прокси
# Способ 3: Через HTTP прокси

# Вариант 1: БЕЗ ПРОКСИ (если VPN включен на компьютере)
USE_VPN = True  # Поставьте True если VPN включен

# Вариант 2: Если нужен SOCKS5 прокси (например, через Tor или другой VPN)
USE_SOCKS5 = False  # Поставьте True если используете SOCKS5 прокси
SOCKS5_HOST = "127.0.0.1"
SOCKS5_PORT = 1080

# Вариант 3: HTTP прокси
USE_HTTP_PROXY = False  # Поставьте True если используете HTTP прокси
HTTP_PROXY_URL = "http://proxy.server.com:8080"

# ============================================
# СОЗДАНИЕ КЛИЕНТА
# ============================================

if USE_HTTP_PROXY:
    # HTTP прокси
    proxy_client = httpx.AsyncClient(
        proxies=HTTP_PROXY_URL,
        timeout=httpx.Timeout(60.0)
    )
    request = HTTPXRequest(client=proxy_client)
    print(f"🔧 Используется HTTP прокси: {HTTP_PROXY_URL}")

elif USE_SOCKS5:
    # SOCKS5 прокси
    proxy_client = httpx.AsyncClient(
        proxies=f"socks5://{SOCKS5_HOST}:{SOCKS5_PORT}",
        timeout=httpx.Timeout(60.0)
    )
    request = HTTPXRequest(client=proxy_client)
    print(f"🔧 Используется SOCKS5 прокси: {SOCKS5_HOST}:{SOCKS5_PORT}")

else:
    # Прямое подключение (без прокси) - нужно включить VPN
    request = None
    if USE_VPN:
        print("🔧 Используется VPN (прямое подключение)")
    else:
        print("⚠️ ВНИМАНИЕ: VPN не включен! Бот может не работать в России.")
        print("💡 Включите VPN (Stretten VPN) на компьютере или используйте прокси.")

# ============================================
# КЛАВИАТУРЫ
# ============================================

def main_menu():
    keyboard = [
        [InlineKeyboardButton("🎲 Получить задание", callback_data="get_task")],
        [InlineKeyboardButton("📊 Задания партнера", callback_data="my_tasks")],
        [InlineKeyboardButton("💑 История", callback_data="history")],
        [InlineKeyboardButton("❤️ Связать с партнером", callback_data="link")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ============================================
# КОМАНДЫ
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.add_user(user.id, user.username)
    
    welcome_text = f"""
✨ Добро пожаловать в *{BOT_NAME}*, {user.first_name}! ✨

💑 Это бот для тебя и твоего партнера. Здесь вы сможете:
• Выполнять задания для сближения (250+ заданий в 6 категориях)
• Отслеживать прогресс друг друга
• Создавать особенные моменты вместе

🔗 Для начала свяжитесь с партнером через кнопку ниже

🌐 VPN статус: {'✅ Включен' if USE_VPN else '⚠️ Не включен'}
    """
    
    await update.message.reply_text(welcome_text, reply_markup=main_menu(), parse_mode='Markdown')

async def link_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if db.get_partner(user_id):
        await update.message.reply_text("✅ Вы уже связаны с партнером!")
        return
    
    if context.args:
        try:
            partner_id = int(context.args[0])
            partner = db.cursor.execute('SELECT user_id FROM users WHERE user_id = ?', (partner_id,)).fetchone()
            if partner:
                db.link_couple(user_id, partner_id)
                await update.message.reply_text(f"✅ Вы успешно связались с партнером!")
                
                try:
                    await context.bot.send_message(
                        chat_id=partner_id,
                        text=f"💑 *{update.effective_user.first_name}* связался(ась) с вами!\nТеперь вы можете выполнять задания вместе!",
                        parse_mode='Markdown'
                    )
                except:
                    pass
            else:
                await update.message.reply_text(
                    "❌ Партнер не найден. Убедитесь, что он запустил бота командой /start",
                    reply_markup=main_menu()
                )
        except ValueError:
            await update.message.reply_text("❌ Неверный формат ID. Используйте: /link 123456789")
        return
    
    await update.message.reply_text(
        "🔗 *КАК СВЯЗАТЬСЯ С ПАРТНЕРОМ:*\n\n"
        "1️⃣ Ваш партнер должен запустить бота командой /start\n"
        "2️⃣ Узнайте Telegram ID партнера через @userinfobot\n"
        "3️⃣ Отправьте команду: `/link ID_партнера`\n\n"
        "📝 *Пример:* `/link 123456789`",
        reply_markup=main_menu(),
        parse_mode='Markdown'
    )

# ============================================
# ОБРАБОТЧИК КНОПОК
# ============================================

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data
    
    if data == "back":
        await query.edit_message_text("🏠 Главное меню:", reply_markup=main_menu())
    
    elif data == "get_task":
        keyboard = []
        for cat_id, cat_info in CATEGORIES.items():
            keyboard.append([InlineKeyboardButton(
                f"{cat_info['emoji']} {cat_info['name']} ({cat_info['count']})",
                callback_data=f"cat_{cat_id}"
            )])
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="back")])
        await query.edit_message_text(
            "📚 *Выберите категорию задания:*",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif data.startswith("cat_"):
        category = data.split("_")[1]
        task_text = get_random_task(category)
        
        if task_text:
            context.user_data['current_category'] = category
            context.user_data['current_task_text'] = task_text
            category_emoji = CATEGORIES.get(category, {}).get("emoji", "✨")
            category_name = CATEGORIES.get(category, {}).get("name", "Задание")
            
            task_display = f"{category_emoji} *{category_name}* {category_emoji}\n\n📌 {task_text}\n\n✨ *После выполнения нажмите кнопку:*"
            keyboard = [[InlineKeyboardButton("✅ Выполнено", callback_data="complete_new")],
                        [InlineKeyboardButton("🔙 Назад", callback_data="get_task")]]
            await query.edit_message_text(
                task_display,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
    
    elif data == "complete_new":
        task_text = context.user_data.get('current_task_text')
        category = context.user_data.get('current_category')
        
        if task_text and category:
            if not db.task_exists(task_text):
                category_name = CATEGORIES.get(category, {}).get("name", category)
                db.save_task(category, task_text, category_name)
            
            task = db.cursor.execute('SELECT id FROM tasks WHERE task_text = ?', (task_text,)).fetchone()
            
            if task:
                context.user_data['pending_task_id'] = task[0]
                context.user_data['pending_task_text'] = task_text
                await query.edit_message_text(
                    f"✨ Вы выбрали задание:\n\n📌 {task_text}\n\n✏️ *Напишите небольшой отчет или комментарий:*"
                )
                context.user_data['awaiting_answer'] = True
        else:
            await query.edit_message_text("❌ Ошибка. Выберите задание заново.", reply_markup=main_menu())
    
    elif data == "my_tasks":
        partner_id = db.get_partner(user_id)
        if not partner_id:
            await query.edit_message_text(
                "🔗 Сначала свяжитесь с партнером! Нажмите кнопку 'Связать с партнером'.",
                reply_markup=main_menu()
            )
            return
        
        pending = db.get_pending_tasks(user_id)
        if pending:
            text = "📋 *Задания, выполненные партнером:*\n\n"
            for task in pending:
                text += f"✨ *{task[5]}*\n💬 Ответ: {task[4]}\n📅 {task[6][:10]}\n\n"
            await query.edit_message_text(text[:4000], reply_markup=main_menu(), parse_mode='Markdown')
        else:
            await query.edit_message_text("📭 Пока нет новых заданий от партнера", reply_markup=main_menu())
    
    elif data == "history":
        history = db.get_history(user_id, 15)
        if history:
            text = "📜 *История выполненных заданий:*\n\n"
            for task, answer, date, username in history:
                text += f"📌 {task}\n👤 {username}\n💭 {answer}\n📅 {date[:10]}\n\n"
            await query.edit_message_text(text[:4000], reply_markup=main_menu(), parse_mode='Markdown')
        else:
            await query.edit_message_text("📭 История пока пуста. Выполните первое задание!", reply_markup=main_menu())
    
    elif data == "link":
        await query.edit_message_text(
            "🔗 *КАК СВЯЗАТЬСЯ С ПАРТНЕРОМ*\n\n"
            "1️⃣ Ваш партнер должен запустить бота командой /start\n"
            "2️⃣ Узнайте Telegram ID партнера через @userinfobot\n"
            "3️⃣ Отправьте команду: `/link ID_партнера`\n\n"
            "📝 *Пример:* `/link 123456789`",
            reply_markup=main_menu(),
            parse_mode='Markdown'
        )
    
    elif data == "help":
        help_text = """
🤖 *LOVE Bot - Помощь*

*Основные возможности:*
• 🎲 Получайте случайные задания из 6 категорий
• ✅ Отмечайте выполненные задания с комментариями
• 👀 Следите за заданиями партнера
• 📜 Просматривайте историю активностей

*Категории заданий:*
🏠 Бытовые задания (50) - для укрепления отношений
💭 Пикантные вопросы (50) - для откровенных разговоров
🔥 Пикантные действия (50) - для разнообразия
✨ Новые ощущения (50) - для экспериментов
🪶 Исследуем фетиш (30) - для открытий
😈 Непристойности (20) - для смелых

*Важно:* Для работы бота необходимо связаться с партнером!
        """
        await query.edit_message_text(help_text, reply_markup=main_menu(), parse_mode='Markdown')

# ============================================
# ОБРАБОТЧИК СООБЩЕНИЙ
# ============================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if context.user_data.get('awaiting_answer'):
        answer = update.message.text
        task_id = context.user_data.get('pending_task_id')
        task_text = context.user_data.get('pending_task_text')
        partner_id = db.get_partner(user_id)
        
        if not partner_id:
            await update.message.reply_text(
                "🔗 Сначала свяжитесь с партнером! Используйте кнопку 'Связать с партнером'.",
                reply_markup=main_menu()
            )
            context.user_data['awaiting_answer'] = False
            return
        
        if task_id and partner_id:
            db.save_completed_task(task_id, user_id, partner_id, answer)
            user = update.effective_user
            
            try:
                await context.bot.send_message(
                    chat_id=partner_id,
                    text=f"💑 *{user.first_name}* выполнил(а) задание!\n\n📌 *{task_text}*\n💬 *Комментарий:* {answer}\n\n✨ Отличная работа!",
                    parse_mode='Markdown'
                )
            except Exception as e:
                logger.error(f"Не удалось отправить уведомление: {e}")
            
            await update.message.reply_text(
                "🎉 *Отлично!* Задание отмечено как выполненное.\n"
                "💌 Ваш партнер получил уведомление.\n\n"
                "Хотите выполнить еще задание? Вернитесь в главное меню!",
                reply_markup=main_menu(),
                parse_mode='Markdown'
            )
            
            context.user_data['awaiting_answer'] = False
            context.user_data['pending_task_id'] = None
            context.user_data['pending_task_text'] = None
            context.user_data['current_task_text'] = None
            context.user_data['current_category'] = None
        else:
            await update.message.reply_text("❌ Ошибка. Попробуйте выбрать задание заново.", reply_markup=main_menu())
            context.user_data['awaiting_answer'] = False
    else:
        await update.message.reply_text(
            "👋 Используйте кнопки меню для навигации.\n"
            "Нажмите /start если меню пропало.",
            reply_markup=main_menu()
        )

# ============================================
# ЗАПУСК БОТА
# ============================================

def main():
    print("=" * 50)
    print("🤖 LOVE BOT - ЗАПУСК")
    print("=" * 50)
    
    print("\n📚 Загрузка заданий в базу данных...")
    all_tasks = get_all_tasks()
    for task_type, task_text, category in all_tasks:
        if not db.task_exists(task_text):
            db.save_task(task_type, task_text, category)
    print(f"✅ Загружено {len(all_tasks)} заданий")
    
    print("\n🌐 НАСТРОЙКА ПОДКЛЮЧЕНИЯ:")
    print(f"   VPN статус: {'✅ ВКЛЮЧЕН' if USE_VPN else '⚠️ ВЫКЛЮЧЕН'}")
    if USE_VPN:
        print("   💡 Убедитесь, что Stretten VPN активен на компьютере")
        print("   📱 Или используйте iPhone как точку доступа")
    
    # Создаем приложение
    if request:
        application = Application.builder().token(TOKEN).request(request).build()
    else:
        application = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("link", link_command))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("\n🚀 Бот запущен!")
    print("📱 Найдите бота в Telegram и нажмите /start")
    print("=" * 50)
    print("\n⚠️ ВАЖНО: Не закрывайте это окно! Бот работает пока терминал открыт.")
    print("💡 Нажмите Ctrl+C для остановки бота.\n")
    
    try:
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        print("\n💡 РЕШЕНИЕ:")
        print("1. Убедитесь, что Stretten VPN включен на компьютере")
        print("2. Или подключите компьютер к Wi-Fi iPhone с включенным VPN")
        print("3. Проверьте интернет-соединение")
        print("4. Перезапустите бота")

if __name__ == "__main__":
    main()
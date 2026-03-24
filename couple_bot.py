# couple_bot.py - ПОЛНЫЙ БОТ С ВСЕМИ ФУНКЦИЯМИ
import logging
import json
import os
import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from tasks_database import TASKS_DB, CATEGORIES, get_random_task

# ============================================
# НАСТРОЙКИ
# ============================================
TOKEN = "8544393911:AAEfbLyoZNxpQ_DxVNqzBDl-HisnPUZ-LLQ"
DATA_FILE = "couples_data.json"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Хранилище
couples = {}

# ============================================
# РАБОТА С ФАЙЛОМ
# ============================================
def save_data():
    try:
        data_to_save = {}
        for user_id, user_data in couples.items():
            data_to_save[str(user_id)] = {
                "partner": user_data.get("partner"),
                "history": user_data.get("history", []),
                "last_activity": user_data.get("last_activity").isoformat() if user_data.get("last_activity") else None,
                "invite_code": user_data.get("invite_code"),
                "blacklist": user_data.get("blacklist", [])
            }
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data_to_save, f, ensure_ascii=False, indent=2)
        print(f"💾 Данные сохранены")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def load_data():
    global couples
    if not os.path.exists(DATA_FILE):
        print("📁 Новый файл данных")
        return
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        for user_id_str, user_data in loaded_data.items():
            user_id = int(user_id_str)
            couples[user_id] = {
                "partner": user_data.get("partner"),
                "history": user_data.get("history", []),
                "last_activity": datetime.fromisoformat(user_data["last_activity"]) if user_data.get("last_activity") else datetime.now(),
                "invite_code": user_data.get("invite_code"),
                "blacklist": user_data.get("blacklist", [])
            }
        print(f"📁 Загружено {len(couples)} пользователей")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

# ============================================
# ГЕНЕРАЦИЯ ССЫЛКИ
# ============================================
import hashlib

def generate_invite_code(user_id):
    return hashlib.sha256(f"{user_id}_{datetime.now().timestamp()}".encode()).hexdigest()[:16]

def get_invite_link(user_id):
    if user_id not in couples:
        return None
    if not couples[user_id].get("invite_code"):
        couples[user_id]["invite_code"] = generate_invite_code(user_id)
        save_data()
    return f"https://t.me/ForCoupleLoveBot?start=invite_{couples[user_id]['invite_code']}"

# ============================================
# ФУНКЦИИ ДЛЯ ЗАДАНИЙ
# ============================================
def get_available_tasks(user_id, category):
    all_tasks = TASKS_DB.get(category, [])
    blacklist = couples.get(user_id, {}).get("blacklist", [])
    available = [t for t in all_tasks if t not in blacklist]
    if not available:
        couples[user_id]["blacklist"] = []
        save_data()
        return all_tasks
    return available

def add_to_blacklist(user_id, task):
    if user_id not in couples:
        return
    if "blacklist" not in couples[user_id]:
        couples[user_id]["blacklist"] = []
    if task not in couples[user_id]["blacklist"]:
        couples[user_id]["blacklist"].append(task)
        save_data()

def get_random_task_with_blacklist(user_id, category):
    available = get_available_tasks(user_id, category)
    if not available:
        return None
    return random.choice(available)

def update_activity(user_id):
    if user_id in couples:
        couples[user_id]["last_activity"] = datetime.now()
        save_data()

def get_inactive_days(user_id):
    if user_id not in couples or "last_activity" not in couples[user_id]:
        return 0
    return (datetime.now() - couples[user_id]["last_activity"]).days

# ============================================
# КЛАВИАТУРЫ
# ============================================
def main_menu(user_id=None):
    keyboard = [
        [InlineKeyboardButton("🎲 Получить задание", callback_data="get_task")],
        [InlineKeyboardButton("📋 Мои задания", callback_data="my_tasks")],
        [InlineKeyboardButton("💑 История партнера", callback_data="partner_history")],
        [InlineKeyboardButton("🔗 Пригласить партнера", callback_data="get_invite_link")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    if user_id and couples.get(user_id, {}).get("partner"):
        keyboard.append([InlineKeyboardButton("🔓 Отвязать", callback_data="unlink")])
    return InlineKeyboardMarkup(keyboard)

def task_menu():
    keyboard = []
    for cat_id, cat_info in CATEGORIES.items():
        keyboard.append([InlineKeyboardButton(
            f"{cat_info['emoji']} {cat_info['name']} ({cat_info['count']})",
            callback_data=f"cat_{cat_id}"
        )])
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="back")])
    return InlineKeyboardMarkup(keyboard)

def task_actions_menu(task, category):
    keyboard = [
        [InlineKeyboardButton("✅ Выполнено", callback_data=f"complete_{category}")],
        [InlineKeyboardButton("🔄 Заменить", callback_data=f"skip_{category}")],
        [InlineKeyboardButton("🚫 Не предлагать", callback_data=f"reject_{category}")],
        [InlineKeyboardButton("🔙 Назад", callback_data="get_task")]
    ]
    return InlineKeyboardMarkup(keyboard)

def after_task_menu():
    keyboard = [
        [InlineKeyboardButton("🎲 Новое задание", callback_data="get_task")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="back")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ============================================
# ОБРАБОТЧИКИ
# ============================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    
    if user_id not in couples:
        couples[user_id] = {
            "partner": None,
            "history": [],
            "last_activity": datetime.now(),
            "invite_code": generate_invite_code(user_id),
            "blacklist": []
        }
        save_data()
    else:
        update_activity(user_id)
    
    # Проверка приглашения
    if context.args:
        arg = context.args[0]
        if arg.startswith("invite_"):
            invite_code = arg[7:]
            for uid, data in couples.items():
                if data.get("invite_code") == invite_code and uid != user_id:
                    if not couples[user_id]["partner"] and not couples[uid]["partner"]:
                        couples[user_id]["partner"] = uid
                        couples[uid]["partner"] = user_id
                        save_data()
                        await update.message.reply_text(
                            f"✅ *Вы связались с партнером!*\n\nТеперь вы можете выполнять задания!",
                            parse_mode='Markdown',
                            reply_markup=main_menu(user_id)
                        )
                        return
    
    partner_status = ""
    if couples[user_id]["partner"]:
        partner_id = couples[user_id]["partner"]
        try:
            chat = await context.bot.get_chat(partner_id)
            partner_status = f"\n💑 *Партнер:* {chat.first_name}"
        except:
            partner_status = f"\n💑 *Партнер:* ID {partner_id}"
    
    days = get_inactive_days(user_id)
    activity = f"\n📊 *Активность:* {days} дней" if days > 0 else ""
    
    await update.message.reply_text(
        f"✨ *Привет, {user.first_name}!* ✨\n\n"
        f"👤 *ID:* `{user_id}`{partner_status}{activity}\n\n"
        f"💑 *Бот для пар*\n\n📌 *Используй кнопки:*",
        parse_mode='Markdown',
        reply_markup=main_menu(user_id)
    )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data
    
    update_activity(user_id)
    
    if data == "back":
        await query.edit_message_text("🏠 Главное меню:", reply_markup=main_menu(user_id))
    
    elif data == "get_task":
        await query.edit_message_text("📚 *Выбери категорию:*", reply_markup=task_menu(), parse_mode='Markdown')
    
    elif data.startswith("cat_"):
        category = data.split("_")[1]
        task = get_random_task_with_blacklist(user_id, category)
        
        if task:
            context.user_data['current_task'] = task
            context.user_data['current_category'] = category
            category_name = CATEGORIES.get(category, {}).get("name", "Задание")
            available = len(get_available_tasks(user_id, category))
            blacklisted = len(couples[user_id].get("blacklist", []))
            
            await query.edit_message_text(
                f"{CATEGORIES[category]['emoji']} *{category_name}*\n\n"
                f"✨ *Задание:*\n{task}\n\n"
                f"📊 *Доступно:* {available} | 🚫 *Отклонено:* {blacklisted}\n\n⬇️ *Выбери действие:*",
                reply_markup=task_actions_menu(task, category),
                parse_mode='Markdown'
            )
    
    elif data.startswith("skip_"):
        category = data.split("_")[1]
        task = get_random_task_with_blacklist(user_id, category)
        
        if task:
            context.user_data['current_task'] = task
            await query.edit_message_text(
                f"🔄 *Задание заменено!*\n\n✨ *Новое задание:*\n{task}",
                reply_markup=task_actions_menu(task, category),
                parse_mode='Markdown'
            )
    
    elif data.startswith("reject_"):
        category = data.split("_")[1]
        old_task = context.user_data.get('current_task')
        
        if old_task:
            add_to_blacklist(user_id, old_task)
            new_task = get_random_task_with_blacklist(user_id, category)
            
            if new_task:
                context.user_data['current_task'] = new_task
                await query.edit_message_text(
                    f"🚫 *Задание отклонено и добавлено в чёрный список!*\n\n✨ *Новое задание:*\n{new_task}",
                    reply_markup=task_actions_menu(new_task, category),
                    parse_mode='Markdown'
                )
            else:
                await query.edit_message_text(
                    f"⚠️ *Все задания отклонены!* Чёрный список очищен.",
                    reply_markup=task_menu(),
                    parse_mode='Markdown'
                )
    
    elif data.startswith("complete_"):
        category = data.split("_")[1]
        task = context.user_data.get('current_task')
        if task:
            await query.edit_message_text(f"✨ *Выполнение:*\n\n📌 {task}\n\n✏️ *Напиши комментарий:*", parse_mode='Markdown')
            context.user_data['awaiting_answer'] = True
    
    elif data == "my_tasks":
        history = couples.get(user_id, {}).get("history", [])
        if history:
            text = "📋 *Мои задания:*\n\n"
            for i, item in enumerate(reversed(history[-15:]), 1):
                text += f"{i}. 📌 {item['task'][:50]}\n   💬 {item['answer'][:50]}\n\n"
            await query.edit_message_text(text[:4000], reply_markup=main_menu(user_id), parse_mode='Markdown')
        else:
            await query.edit_message_text("📭 *Нет выполненных заданий*", reply_markup=main_menu(user_id), parse_mode='Markdown')
    
    elif data == "partner_history":
        partner_id = couples.get(user_id, {}).get("partner")
        if not partner_id:
            await query.edit_message_text("🔗 *Сначала свяжись с партнером!*", reply_markup=main_menu(user_id), parse_mode='Markdown')
            return
        
        partner_history = couples.get(partner_id, {}).get("history", [])
        if partner_history:
            text = "📋 *Задания партнера:*\n\n"
            for i, item in enumerate(reversed(partner_history[-15:]), 1):
                text += f"{i}. 📌 {item['task'][:50]}\n   💬 {item['answer'][:50]}\n\n"
            await query.edit_message_text(text[:4000], reply_markup=main_menu(user_id), parse_mode='Markdown')
        else:
            await query.edit_message_text("📭 *Партнер еще не выполнил заданий*", reply_markup=main_menu(user_id), parse_mode='Markdown')
    
    elif data == "get_invite_link":
        link = get_invite_link(user_id)
        await query.edit_message_text(
            f"🔗 *Пригласи партнера*\n\nОтправь ссылку:\n`{link}`\n\nПосле перехода вы автоматически свяжетесь!",
            reply_markup=main_menu(user_id),
            parse_mode='Markdown'
        )
    
    elif data == "unlink":
        partner_id = couples.get(user_id, {}).get("partner")
        if partner_id:
            couples[user_id]["partner"] = None
            couples[partner_id]["partner"] = None
            save_data()
            await query.edit_message_text("🔓 *Вы отвязались от партнера*", reply_markup=main_menu(user_id), parse_mode='Markdown')
    
    elif data == "help":
        await query.edit_message_text(
            "🤖 *Помощь*\n\n"
            "📌 *Команды:*\n/start - начать\n\n"
            "📌 *Кнопки:*\n🎲 Задание - выбрать категорию\n"
            "📋 Мои задания - история\n💑 История партнера\n"
            "🔗 Пригласить - ссылка для связи\n\n"
            "📌 *Действия с заданием:*\n✅ Выполнено - написать комментарий\n"
            "🔄 Заменить - другое задание\n"
            "🚫 Не предлагать - в чёрный список\n\n"
            "📌 *Уведомления:*\n5, 7, 10 дней без заданий - напоминания",
            reply_markup=main_menu(user_id),
            parse_mode='Markdown'
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    update_activity(user_id)
    
    if context.user_data.get('awaiting_answer'):
        answer = update.message.text
        task = context.user_data.get('current_task')
        partner_id = couples.get(user_id, {}).get("partner")
        
        if partner_id:
            if 'history' not in couples[user_id]:
                couples[user_id]['history'] = []
            couples[user_id]['history'].append({
                "task": task,
                "answer": answer,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            save_data()
            
            try:
                await context.bot.send_message(
                    chat_id=partner_id,
                    text=f"💑 *{update.effective_user.first_name}* выполнил(а):\n\n📌 {task}\n💬 {answer}",
                    parse_mode='Markdown'
                )
                await update.message.reply_text("✅ *Выполнено!* Партнер уведомлен.", reply_markup=after_task_menu(), parse_mode='Markdown')
            except:
                await update.message.reply_text("✅ *Выполнено!*", reply_markup=after_task_menu(), parse_mode='Markdown')
        else:
            await update.message.reply_text("🔗 *Сначала свяжись с партнером!*", reply_markup=main_menu(user_id), parse_mode='Markdown')
        
        context.user_data['awaiting_answer'] = False
        context.user_data['current_task'] = None
    else:
        await update.message.reply_text("👋 *Используй кнопки!*", reply_markup=main_menu(user_id), parse_mode='Markdown')

# ============================================
# ЗАПУСК
# ============================================
async def check_inactivity(context: ContextTypes.DEFAULT_TYPE):
    print("🔍 Проверка активности...")
    now = datetime.now()
    for user_id, data in couples.items():
        last_active = data.get("last_activity")
        if not last_active:
            continue
        days = (now - last_active).days
        if days == 5:
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="💔 *5 дней без заданий!* Партнер скучает 😔\n🎲 Нажми 'Получить задание'!",
                    parse_mode='Markdown'
                )
            except:
                pass
        elif days == 7:
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="⚠️ *7 дней без заданий!* Отношения требуют внимания 💕",
                    parse_mode='Markdown'
                )
            except:
                pass
        elif days == 10:
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="🔥 *10 дней без активности!* Сделай сюрприз партнеру! 💪",
                    parse_mode='Markdown'
                )
                if data.get("partner"):
                    await context.bot.send_message(
                        chat_id=data["partner"],
                        text=f"💑 *Напоминание:* Партнер не выполнял задания 10 дней.\n🤗 Напомни о себе!",
                        parse_mode='Markdown'
                    )
            except:
                pass

def main():
    load_data()
    print("=" * 50)
    print("🚀 ЗАПУСК LOVE БОТА")
    print(f"📊 Категории: {len(CATEGORIES)} | Заданий: {sum(len(v) for v in TASKS_DB.values())}")
    print("=" * 50)
    
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    job_queue = app.job_queue
    if job_queue:
        job_queue.run_repeating(check_inactivity, interval=86400, first=10)
        print("✅ Проверка неактивности (каждые 24 часа)")
    
    print("✅ Бот запущен!")
    print("📱 Бот: @ForCoupleLoveBot")
    print("=" * 50)
    
    app.run_polling()

if __name__ == "__main__":
    main()
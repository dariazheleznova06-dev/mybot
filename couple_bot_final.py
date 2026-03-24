# couple_bot_final.py - ПОЛНАЯ ВЕРСИЯ БОТА С ИСТОРИЕЙ
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ============================================
# НАСТРОЙКИ
# ============================================
TOKEN = "8544393911:AAEfbLyoZNxpQ_DxVNqzBDl-HisnPUZ-LLQ"  # Ваш токен

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ============================================
# БАЗА ЗАДАНИЙ (60 заданий)
# ============================================
TASKS = {
    "regular": [
        "🧹 Убери в квартире, пока партнер отдыхает",
        "🍳 Приготовь завтрак в постель",
        "💆‍♀️ Сделай расслабляющий массаж",
        "📝 Напиши список из 10 вещей, за которые ты благодарен(на) партнеру",
        "🎁 Купи маленький подарок 'просто потому что'",
        "🧺 Постирай и аккуратно сложи вещи партнера",
        "🍝 Приготовите ужин вместе",
        "📱 Проведите вечер без телефонов",
        "🕯️ Организуй романтический ужин при свечах",
        "🛁 Набери ванну с пеной",
        "💌 Напиши любовное письмо",
        "🌿 Купи комнатное растение и назовите его вместе",
        "🎨 Организуй вечер рисования",
        "📚 Читайте вслух любимую книгу",
        "🎵 Создайте совместный плейлист",
        "🧘 Займитесь йогой вместе",
        "☕ Устройте свидание в новой кофейне",
        "🚶‍♂️ Прогуляйтесь и поговорите о мечтах",
        "📸 Сделайте серию смешных совместных фото",
        "🎮 Поиграйте в настольную игру"
    ],
    "intimate": [
        "💋 Поцелуй партнера туда, куда обычно не целуешь",
        "🔥 Займитесь сексом перед зеркалом",
        "🛁 Примите душ вместе и намыльте друг друга",
        "👄 Сделай минет/куннилингус в неожиданный момент",
        "🧴 Сделай полный массаж тела с маслом",
        "😈 Разбуди партнера оральными ласками",
        "🎲 Поиграйте в 'горячо-холодно' с поцелуями",
        "🕯️ Устройте вечер с наручниками",
        "👅 Ласкайте друг друга языком по всему телу",
        "🎭 Разыграйте сцену 'незнакомцы в баре'",
        "📸 Сделайте совместное эротическое фото",
        "💬 Отправьте откровенное сообщение среди дня",
        "🍓 Используйте еду во время прелюдии",
        "🧊 Поиграйте с кубиком льда",
        "👁️ Займитесь сексом с завязанными глазами",
        "🪶 Используйте перо для ласк",
        "🔄 Смените роли",
        "🛋️ Займитесь сексом не в кровати",
        "💦 Доведите партнера до оргазма, не раздеваясь",
        "👄 Шепчите грязные фразы на ухо"
    ],
    "questions": [
        "🔥 Какая часть моего тела тебя заводит больше всего?",
        "💭 Как часто ты думаешь обо мне в сексуальном контексте?",
        "🛌 Какая у тебя самая яркая фантазия обо мне?",
        "💋 Где, кроме кровати, ты хотел(а) бы заняться сексом?",
        "👙 Какое белье на мне тебе нравится больше всего?",
        "🎭 Хочешь попробовать ролевые игры?",
        "🔗 Есть фантазии, которые стесняешься озвучить?",
        "🗣️ Что из того, что я говорю во время секса, заводит тебя?",
        "🕯️ Что важнее: атмосфера или спонтанность?",
        "🍷 Что помогает тебе расслабиться?",
        "👅 Что любишь больше: давать или получать?",
        "🛁 Хотел(а) бы секс в душе?",
        "🎥 Хотел(а) бы снять интимное видео?",
        "👀 Предпочитаешь смотреть или закрывать глаза?",
        "🔄 Как относишься к быстрому сексу?",
        "🌙 Как часто мастурбируешь, думая обо мне?",
        "😈 В роли кого видишь себя?",
        "🌅 Что лучше: утренний секс или ночной?",
        "💬 Что мне говорить, чтобы ты завелся(ась)?",
        "💌 Что хотел(а) бы изменить в нашей сексуальной жизни?"
    ]
}

CATEGORIES = {
    "regular": {"name": "🏠 Бытовые задания", "emoji": "🏠", "count": 20},
    "intimate": {"name": "🔥 Пикантные действия", "emoji": "🔥", "count": 20},
    "questions": {"name": "💭 Пикантные вопросы", "emoji": "💭", "count": 20}
}

# Хранилище данных
couples = {}  # {user_id: {"partner": partner_id, "history": []}}

# ============================================
# КЛАВИАТУРЫ
# ============================================
def main_menu():
    """Главное меню с новыми кнопками"""
    keyboard = [
        [InlineKeyboardButton("🎲 Получить задание", callback_data="get_task")],
        [InlineKeyboardButton("📋 Мои выполненные задания", callback_data="my_tasks")],
        [InlineKeyboardButton("💑 История партнера", callback_data="partner_history")],
        [InlineKeyboardButton("❤️ Связать с партнером", callback_data="link")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    return InlineKeyboardMarkup(keyboard)

def task_menu():
    """Меню выбора категории заданий"""
    keyboard = []
    for cat_id, cat_info in CATEGORIES.items():
        keyboard.append([InlineKeyboardButton(
            f"{cat_info['emoji']} {cat_info['name']} ({cat_info['count']})",
            callback_data=f"cat_{cat_id}"
        )])
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="back")])
    return InlineKeyboardMarkup(keyboard)

def after_task_menu():
    """Меню после выполнения задания"""
    keyboard = [
        [InlineKeyboardButton("🎲 Новое задание", callback_data="get_task")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="back")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ============================================
# ОБРАБОТЧИКИ
# ============================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    print(f"✅ /start от {user.id} - {user.first_name}")
    
    # Сохраняем пользователя
    if user.id not in couples:
        couples[user.id] = {"partner": None, "history": []}
    
    # Проверяем, есть ли партнер
    partner_status = ""
    if couples[user.id]["partner"]:
        partner_status = f"\n💑 Связан с партнером: ✅"
    
    await update.message.reply_text(
        f"✨ Привет, {user.first_name}! ✨\n\n"
        f"👤 Твой ID: `{user.id}`{partner_status}\n\n"
        f"💑 Это бот для тебя и твоего партнера.\n\n"
        f"📌 Используй кнопки ниже:",
        reply_markup=main_menu(),
        parse_mode='Markdown'
    )

async def link_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /link для связи с партнером"""
    user_id = update.effective_user.id
    
    # Проверяем, есть ли уже связь
    if couples.get(user_id, {}).get("partner"):
        await update.message.reply_text("✅ Вы уже связаны с партнером!")
        return
    
    if context.args:
        try:
            partner_id = int(context.args[0])
            
            # Проверяем, существует ли партнер
            if partner_id not in couples:
                await update.message.reply_text(
                    "❌ Партнер не найден. Убедитесь, что он запустил бота командой /start",
                    reply_markup=main_menu()
                )
                return
            
            # Проверяем, не связан ли уже партнер с кем-то
            if couples[partner_id].get("partner"):
                await update.message.reply_text(
                    "❌ Этот партнер уже связан с другим пользователем",
                    reply_markup=main_menu()
                )
                return
            
            # Связываем
            couples[user_id]["partner"] = partner_id
            couples[partner_id]["partner"] = user_id
            
            await update.message.reply_text(
                f"✅ Вы успешно связались с партнером (ID: {partner_id})!\n\n"
                f"Теперь вы можете выполнять задания вместе!",
                reply_markup=main_menu()
            )
            
            # Уведомляем партнера
            try:
                await context.bot.send_message(
                    chat_id=partner_id,
                    text=f"💑 *{update.effective_user.first_name}* связался(ась) с вами!\n\n"
                         f"Теперь вы можете выполнять задания вместе!\n"
                         f"Нажмите /start чтобы начать!",
                    parse_mode='Markdown'
                )
            except:
                pass
                
        except ValueError:
            await update.message.reply_text(
                "❌ Неверный формат. Используйте: /link 123456789",
                reply_markup=main_menu()
            )
    else:
        await update.message.reply_text(
            "🔗 *КАК СВЯЗАТЬСЯ С ПАРТНЕРОМ:*\n\n"
            "1️⃣ Партнер запускает бота командой /start\n"
            "2️⃣ Узнайте Telegram ID партнера (он увидит его при /start)\n"
            "3️⃣ Отправьте команду:\n`/link ID_партнера`\n\n"
            f"📝 Твой ID: `{update.effective_user.id}`",
            parse_mode='Markdown',
            reply_markup=main_menu()
        )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка всех кнопок"""
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data
    
    # ========== НАВИГАЦИЯ ==========
    if data == "back":
        await query.edit_message_text("🏠 Главное меню:", reply_markup=main_menu())
    
    # ========== ПОЛУЧИТЬ ЗАДАНИЕ ==========
    elif data == "get_task":
        await query.edit_message_text(
            "📚 *Выберите категорию задания:*\n\n"
            "🏠 Бытовые - для укрепления отношений\n"
            "🔥 Пикантные действия - для разнообразия\n"
            "💭 Пикантные вопросы - для откровенных разговоров",
            reply_markup=task_menu(),
            parse_mode='Markdown'
        )
    
    # ========== ВЫБОР КАТЕГОРИИ ==========
    elif data.startswith("cat_"):
        category = data.split("_")[1]
        import random
        tasks = TASKS.get(category, [])
        if tasks:
            task = random.choice(tasks)
            context.user_data['current_task'] = task
            context.user_data['current_category'] = category
            
            category_name = CATEGORIES.get(category, {}).get("name", "Задание")
            
            await query.edit_message_text(
                f"📌 *{category_name}*\n\n"
                f"✨ {task} ✨\n\n"
                f"✅ *После выполнения нажмите кнопку:*",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("✅ Выполнено", callback_data="complete")],
                    [InlineKeyboardButton("🔙 Другое задание", callback_data="get_task")],
                    [InlineKeyboardButton("🏠 Главное меню", callback_data="back")]
                ]),
                parse_mode='Markdown'
            )
    
    # ========== ВЫПОЛНЕНИЕ ЗАДАНИЯ ==========
    elif data == "complete":
        task = context.user_data.get('current_task')
        if task:
            await query.edit_message_text(
                f"✨ *Выполнение задания:*\n\n"
                f"📌 {task}\n\n"
                f"✏️ *Напишите комментарий о том, как это прошло:*",
                parse_mode='Markdown'
            )
            context.user_data['awaiting_answer'] = True
    
    # ========== МОИ ВЫПОЛНЕННЫЕ ЗАДАНИЯ ==========
    elif data == "my_tasks":
        history = couples.get(user_id, {}).get("history", [])
        if history:
            text = "📋 *Мои выполненные задания:*\n\n"
            for i, item in enumerate(reversed(history[-10:]), 1):  # последние 10
                text += f"{i}. 📌 {item['task']}\n   💬 *{item['answer']}*\n\n"
            await query.edit_message_text(text[:4000], reply_markup=main_menu(), parse_mode='Markdown')
        else:
            await query.edit_message_text(
                "📭 *Вы еще не выполнили ни одного задания*\n\n"
                "Нажмите '🎲 Получить задание' чтобы начать!",
                reply_markup=main_menu(),
                parse_mode='Markdown'
            )
    
    # ========== ИСТОРИЯ ПАРТНЕРА ==========
    elif data == "partner_history":
        partner_id = couples.get(user_id, {}).get("partner")
        if not partner_id:
            await query.edit_message_text(
                "🔗 *Сначала свяжитесь с партнером!*\n\n"
                "Нажмите кнопку '❤️ Связать с партнером'",
                reply_markup=main_menu(),
                parse_mode='Markdown'
            )
            return
        
        partner_history = couples.get(partner_id, {}).get("history", [])
        if partner_history:
            # Получаем имя партнера
            partner_name = "Партнер"
            try:
                chat = await context.bot.get_chat(partner_id)
                partner_name = chat.first_name
            except:
                pass
            
            text = f"📋 *Выполненные задания {partner_name}:*\n\n"
            for i, item in enumerate(reversed(partner_history[-10:]), 1):
                text += f"{i}. 📌 {item['task']}\n   💬 *{item['answer']}*\n\n"
            await query.edit_message_text(text[:4000], reply_markup=main_menu(), parse_mode='Markdown')
        else:
            await query.edit_message_text(
                f"📭 *Партнер еще не выполнил ни одного задания*\n\n"
                f"Будьте первым, кто начнет!",
                reply_markup=main_menu(),
                parse_mode='Markdown'
            )
    
    # ========== СВЯЗЬ С ПАРТНЕРОМ ==========
    elif data == "link":
        await query.edit_message_text(
            f"🔗 *КАК СВЯЗАТЬСЯ С ПАРТНЕРОМ*\n\n"
            f"1️⃣ Попроси партнера запустить бота командой /start\n"
            f"2️⃣ Узнайте его ID (он увидит при /start)\n"
            f"3️⃣ Отправь команду:\n`/link ID_партнера`\n\n"
            f"📝 *Твой ID:* `{user_id}`\n\n"
            f"Или отправь эту команду партнеру, чтобы он связался с тобой:",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📋 Скопировать команду", callback_data=f"copy_link_{user_id}")]
            ]),
            parse_mode='Markdown'
        )
    
    elif data.startswith("copy_link_"):
        target_id = data.split("_")[2]
        await query.edit_message_text(
            f"📋 *Отправь партнеру эту команду:*\n\n"
            f"`/link {target_id}`\n\n"
            f"После того как партнер отправит команду, вы будете связаны!",
            reply_markup=main_menu(),
            parse_mode='Markdown'
        )
    
    # ========== ПОМОЩЬ ==========
    elif data == "help":
        await query.edit_message_text(
            "🤖 *Помощь*\n\n"
            "📌 *Команды:*\n"
            "/start - начать работу\n"
            "/link ID - связаться с партнером\n\n"
            "📌 *Кнопки меню:*\n"
            "🎲 Получить задание - выбрать задание\n"
            "📋 Мои выполненные задания - моя история\n"
            "💑 История партнера - что выполнил партнер\n"
            "❤️ Связать с партнером - инструкция по связи\n\n"
            "📌 *Категории заданий:*\n"
            "🏠 Бытовые задания - для укрепления отношений\n"
            "🔥 Пикантные действия - для разнообразия\n"
            "💭 Пикантные вопросы - для откровенных разговоров\n\n"
            "💡 *Совет:* После выполнения задания напиши комментарий!\n"
            "📨 Партнер получит уведомление.",
            parse_mode='Markdown',
            reply_markup=main_menu()
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений (комментарии к заданиям)"""
    user_id = update.effective_user.id
    
    if context.user_data.get('awaiting_answer'):
        answer = update.message.text
        task = context.user_data.get('current_task')
        partner_id = couples.get(user_id, {}).get("partner")
        
        if partner_id:
            # Сохраняем в историю пользователя
            if 'history' not in couples[user_id]:
                couples[user_id]['history'] = []
            couples[user_id]['history'].append({
                "task": task, 
                "answer": answer,
                "date": str(update.message.date)
            })
            
            # Отправляем уведомление партнеру
            try:
                await context.bot.send_message(
                    chat_id=partner_id,
                    text=f"💑 *{update.effective_user.first_name}* выполнил(а) задание!\n\n"
                         f"📌 *Задание:* {task}\n"
                         f"💬 *Комментарий:* {answer}\n\n"
                         f"✨ Отличная работа!",
                    parse_mode='Markdown'
                )
                await update.message.reply_text(
                    "✅ *Задание выполнено!*\n\n"
                    "💌 Партнер получил уведомление.\n\n"
                    "Хотите выполнить еще задание?",
                    reply_markup=after_task_menu(),
                    parse_mode='Markdown'
                )
            except Exception as e:
                await update.message.reply_text(
                    "✅ *Задание выполнено!*\n\n"
                    "⚠️ Не удалось уведомить партнера. Убедитесь, что он связан с вами.",
                    reply_markup=after_task_menu(),
                    parse_mode='Markdown'
                )
        else:
            await update.message.reply_text(
                "🔗 *Сначала свяжитесь с партнером!*\n\n"
                "Нажмите кнопку '❤️ Связать с партнером'",
                reply_markup=main_menu(),
                parse_mode='Markdown'
            )
        
        context.user_data['awaiting_answer'] = False
        context.user_data['current_task'] = None
    else:
        await update.message.reply_text(
            "👋 *Используй кнопки меню!*\n\n"
            "Нажми /start если меню пропало.",
            reply_markup=main_menu(),
            parse_mode='Markdown'
        )

# ============================================
# ЗАПУСК
# ============================================
def main():
    print("=" * 50)
    print("🚀 ЗАПУСК LOVE БОТА")
    print("=" * 50)
    
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("link", link_command))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("✅ Бот запущен!")
    print(f"📱 Бот: @ForCoupleLoveBot")
    print("💡 Напиши /start в Telegram")
    print("=" * 50)
    print("\n📌 Доступные кнопки:")
    print("   🎲 Получить задание - выбор задания")
    print("   📋 Мои выполненные задания - ваша история")
    print("   💑 История партнера - что выполнил партнер")
    print("   ❤️ Связать с партнером - инструкция")
    print("   ℹ️ Помощь - справка")
    print("=" * 50)
    
    app.run_polling()

if __name__ == "__main__":
    main()
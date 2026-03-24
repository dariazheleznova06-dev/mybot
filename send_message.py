from telegram import Bot
import asyncio

TOKEN = "8666292313:AAGkNzGYsT510RGtwbA_urskFnEsU3dIhnY"

async def send():
    bot = Bot(token=TOKEN)
    
    # 🔴 ВСТАВЬТЕ СВОЙ TELEGRAM ID (узнайте у @userinfobot)
    YOUR_ID = 992358605  # ЗАМЕНИТЕ НА СВОЙ ID!
    
    try:
        await bot.send_message(chat_id=YOUR_ID, text="✅ Тестовое сообщение от бота!")
        print("Сообщение отправлено!")
    except Exception as e:
        print(f"Ошибка: {e}")

asyncio.run(send())
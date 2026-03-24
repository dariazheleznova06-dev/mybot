from telegram import Bot

TOKEN = "8666292313:AAGkNzGYsT510RGtwbA_urskFnEsU3dIhnY"

async def test():
    bot = Bot(token=TOKEN)
    me = await bot.get_me()
    print(f"Бот найден: @{me.username}")

import asyncio
asyncio.run(test())

# check_new_bot.py
import requests

# 🔴 ВСТАВЬТЕ СЮДА НОВЫЙ ТОКЕН
NEW_TOKEN = "8544393911:AAEfbLyoZNxpQ_DxVNqzBDl-HisnPUZ-LLQ"  # ЗАМЕНИТЕ НА НОВЫЙ ТОКЕН!

print("="*50)
print("ПРОВЕРКА НОВОГО БОТА")
print("="*50)

# Проверяем токен
r = requests.get(f"https://api.telegram.org/bot{NEW_TOKEN}/getMe")
if r.status_code == 200:
    data = r.json()
    if data.get("ok"):
        bot_name = data["result"]["first_name"]
        bot_username = data["result"]["username"]
        print(f"\n✅ Бот найден!")
        print(f"   Имя: {bot_name}")
        print(f"   Username: @{bot_username}")
        print(f"   ID: {data['result']['id']}")
    else:
        print(f"\n❌ Ошибка: {data}")
else:
    print(f"\n❌ Токен не работает! Статус: {r.status_code}")

print("\n" + "="*50)
print("ТЕПЕРЬ В TELEGRAM:")
print(f"1. Найди бота: @{bot_username if 'bot_username' in locals() else '...'}")
print("2. Напиши: /start")
print("3. Вернись сюда и нажми Enter")
print("="*50)

input("\n📱 Нажми Enter после того как написал /start...")

# Проверяем полученные сообщения
r = requests.get(f"https://api.telegram.org/bot{NEW_TOKEN}/getUpdates")
print(f"\n📨 Полученные сообщения:")
print(r.json())

if r.json().get("result"):
    print("\n✅ Сообщение получено! Бот работает!")
else:
    print("\n❌ Сообщений нет. Проверь:")
    print("   - Правильного ли бота нашел?")
    print("   - Написал ли /start?")
    print("   - Включен ли VPN?")
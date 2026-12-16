import json
import os
import random
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# ===== НАСТРОЙКИ =====
BOT_TOKEN = "9259109529:AAFJMXyv3urrFiRAEJbQ_b4A28AU0Ucfu-o"
SEND_HOUR = 15
SEND_MINUTE = 16
QUARANTINE_DAYS = 7

PHRASES = [
    "Ладно, молодая леди, хватит в телефоне зависать, пора подушку обнимать, сны цветные наблюдать, а не мемы до утра листать, завтра ведь опять вставать, так что выключай экран.",
    "Слушай, молодая леди, ты уже зеваешь, а всё ещё листаешь, ложись-ка ты в кровать, сны сладкие видать, а утром встанешь, и опять всё повторять, так что марш в кровать.",
    "Молодая леди, будь добра, отложи ты телефон, он ведь не влюблён, а подушка ждёт тебя, обнимет нежно, не звеня, приснится тебе пусть покой.",
    "Ладно, молодая леди, хватит экран теребить, пора глаза закрыть, пусть приснится тебе лес, полный шорохов и чудес, а не лента новостей, что жужжит до потолстей, так что гаси свой маяк, а то тьма обидится, дай ей знак.",
    "Слушай, молодая леди, ты зеваешь, как сова, а слова твои - трава, что растёт в ночной тиши, так что рот свой прикуси, очи ясные закрой, и усни, как под горой, а не то придут кошмары, и начнут свои пожары.",
    "Молодая леди, слышишь скрип? Это не мышь, это ночи всхлип, она пришла тебя забрать, а ты всё пытаешься что-то листать, так что выключи свет, закрой глаза, пусть приснится тебе не гроза, а тихий лес и старый пень, и я на пороге, в пальто, весь день.",
    "Молодая леди, желаю тебе сна, как у реки под луной: тихого, глубокого, серебряного, чтобы звёзды шептали тебе что-то доброе, а забота не тревожила до рассвета.",
    "Мазохистка, ку привет, или леди ты хотеть, молодой красивой быть но увы расклад другой, в снах произошел некий сбой, будешь ждать ты там людей, негров и красивых фей но придет туда один восьми главы Дзензинпин будет он там говорит \"Тспахи ала хейр\"."
]

DATA_FILE = "bot_data.json"

# ===== ХРАНЕНИЕ =====
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"chat_ids": [], "history": {}}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ===== ВЫБОР ФРАЗЫ =====
def pick_phrase(data):
    history = data["history"]
    now = datetime.now()
    available = []
    for i in range(len(PHRASES)):
        last_str = history.get(str(i))
        if not last_str:
            available.append(i)
        else:
            last = datetime.fromisoformat(last_str)
            if now - last >= timedelta(days=QUARANTINE_DAYS):
                available.append(i)
    if not available:
        available = list(range(len(PHRASES)))
    chosen = random.choice(available)
    history[str(chosen)] = now.isoformat()
    return PHRASES[chosen]

# ===== КОМАНДА /start =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    data = load_data()
    if chat_id not in data["chat_ids"]:
        data["chat_ids"].append(chat_id)
        save_data(data)
    await update.message.reply_text("Жди 23:30, Барышня 😊")

# ===== ЕЖЕДНЕВНАЯ ОТПРАВКА =====
async def send_night(context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    if not data["chat_ids"]:
        return
    phrase = pick_phrase(data)
    save_data(data)

    for chat_id in list(data["chat_ids"]):
        try:
            await context.bot.send_message(chat_id=chat_id, text=phrase)
        except Exception as e:
            print(f"Ошибка отправки {chat_id}: {e}")
            # если пользователь заблокировал бота — удаляем
            if "403" in str(e) or "blocked" in str(e).lower():
                data["chat_ids"].remove(chat_id)
                save_data(data)

# ===== ЗАПУСК =====
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))

    # планировщик на 23:30 каждый день
    app.job_queue.run_daily(
        send_night,
        time=time(hour=SEND_HOUR, minute=SEND_MINUTE, tzinfo=ZoneInfo("Europe/Minsk")),
        name="night_message"
    )

    print("Бот запущен. Ожидание сообщений...")
    app.run_polling()

if __name__ == "__main__":
    main()
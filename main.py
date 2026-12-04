import telebot
import requests
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = "8842489487:AAFoPuyJ_xVrrnU2FmBCSYgHN51eAJ0pm44"
SUBGRAM_KEY = "9bcffbde1d5ca72cf14f3d7d86a3dfe2b2f6eff3b625fb6f6440b5c2f0b828ee"
CUSTOM_PASSWORD = "Пароль от кастомки: 4912"

bot = telebot.TeleBot(BOT_TOKEN)

def check_subgram(user_id, chat_id):
    headers = {"Auth": SUBGRAM_KEY, "Content-Type": "application/json"}
    data = {"UserId": str(user_id), "ChatId": str(chat_id)}
    try:
        res = requests.post("https://subgram.ru", json=data, headers=headers, timeout=5)
        return res.json()
    except Exception:
        return {"status": "ok"}

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    result = check_subgram(user_id, chat_id)
    
    if result.get("status") == "warning" and result.get("links"):
        markup = InlineKeyboardMarkup()
        for i, link in enumerate(result["links"], 1):
            markup.add(InlineKeyboardButton(f"📢 Подписаться на спонсора {i}", url=link))
        markup.add(InlineKeyboardButton("✅ Я подписался / Проверить", callback_data="check"))
        bot.send_message(chat_id, "Чтобы получить пароль от кастомки, подпишись на каналы ниже:", reply_markup=markup)
    else:
        bot.send_message(chat_id, f"✅ Доступ открыт!\n\n🔑 {CUSTOM_PASSWORD}")

@bot.callback_query_handler(func=lambda call: call.data == "check")
def callback_check(call):
    result = check_subgram(call.from_user.id, call.message.chat.id)
    if result.get("status") == "warning" and result.get("links"):
        bot.answer_callback_query(call.id, "❌ Вы подписались не на все каналы!", show_alert=True)
    else:
        bot.edit_message_text(f"✅ Доступ открыт!\n\n🔑 {CUSTOM_PASSWORD}", call.message.chat.id, call.message.message_id)

print("Бот успешно запущен!")
bot.infinity_polling()

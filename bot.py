import os
import telebot
from flask import Flask, request
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_IDS = [int(x.strip()) for x in os.environ.get("MY_ID", "").split(",") if x.strip().isdigit()]

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

user_data = {}
user_state = {}
reply_map = {}

def main_menu():
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Common Problems 📋", callback_data="common"),
        InlineKeyboardButton("Change UID ✏️", callback_data="change_uid")
    )
    markup.add(InlineKeyboardButton("Contact support", callback_data="contact"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    user_state[message.chat.id] = "ask_uid"
    bot.send_message(message.chat.id, "Hello dear, before we proceed to your concern, can i have your UID number ?")

@bot.message_handler(func=lambda m: True)
def handle_msg(message):
    chat_id = message.chat.id
    text = message.text or ""

    # ADMIN REPLY - User ko wapas bhejo
    if chat_id in ADMIN_IDS:
        if message.reply_to_message:
            user_chat_id = reply_map.get(message.reply_to_message.message_id)
            if user_chat_id:
                if text:
                    bot.send_message(user_chat_id, f"Admin: {text}")
                bot.send_message(chat_id, "✅ Reply user ko bhej diya gaya")
                return
        bot.send_message(chat_id, "Reply karne ke liye user ke message pe Reply dabake likho.")
        return

    state = user_state.get(chat_id)

    if state == "ask_uid":
        user_data[chat_id] = {"uid": text}
        user_state[chat_id] = "menu"
        bot.send_message(chat_id, f"Your UID : {text}\n\nSelect a common issue or contact support for further assistance:", reply_markup=main_menu())
        return

    if state == "ask_issue":
        uid = user_data.get(chat_id, {}).get("uid", "No UID")
        for admin_id in ADMIN_IDS:
            sent = bot.send_message(admin_id, f"🆕 New Support Request\n\nUID: {uid}\nUser: @{message.from_user.username}\nID: {chat_id}\nIssue: {text}\n\n--- Reply karne ke liye is message pe Reply dabao ---")
            reply_map[sent.message_id] = chat_id
        bot.send_message(chat_id, "Your message has been sent to support. They will contact you soon!")
        user_state[chat_id] = "menu"
        return

    bot.send_message(chat_id, "Please type /start to begin.")

@bot.callback_query_handler(func=lambda call: True)
def handle_btn(call):
    chat_id = call.message.chat.id
    if call.data == "change_uid":
        user_state[chat_id] = "ask_uid"
        bot.send_message(chat_id, "Hello dear, before we proceed to your concern, can i have your UID number ?")
    elif call.data == "common":
        bot.send_message(chat_id, "Common Problems:\n1. Deposit Issue\n2. Withdrawal Issue\n3. Account Issue\n\nPlease select Contact support and describe your issue.")
    elif call.data == "contact":
        user_state[chat_id] = "ask_issue"
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("Back ↩️", callback_data="back"))
        bot.send_message(chat_id, "Please describe the issue you are experiencing:", reply_markup=markup)
    elif call.data == "back":
        bot.send_message(chat_id, f"Your UID : {user_data.get(chat_id, {}).get('uid','')}\n\nSelect a common issue or contact support for further assistance:", reply_markup=main_menu())
    bot.answer_callback_query(call.id)

@app.route('/' + BOT_TOKEN, methods=['POST'])
def webhook():
    json_str = request.get_data().decode('UTF-8')
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return "OK", 200

@app.route('/')
def index():
    return "Bot is Live!", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    webhook_url = os.environ.get("RENDER_EXTERNAL_URL")
    if webhook_url:
        bot.remove_webhook()
        bot.set_webhook(url=webhook_url + '/' + BOT_TOKEN)
    app.run(host="0.0.0.0", port=port)

import os
import telebot
import threading
import time
from datetime import datetime
# ================= CONFIG =================
BOT_TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(BOT_TOKEN)
ADMIN_IDS = [8920643547, 8504282924]
user_state = {}
admin_reply_state = {}
user_data = {}
# ================= KEYBOARDS =================
def main_keyboard():
    markup = telebot.types.InlineKeyboardMarkup()
    btn1 = telebot.types.InlineKeyboardButton("📩 Contact Support", callback_data="contact_support")
    btn2 = telebot.types.InlineKeyboardButton("ℹ️ Help", callback_data="help")
    btn3 = telebot.types.InlineKeyboardButton("📊 My Status", callback_data="my_status")
    markup.add(btn1)
    markup.add(btn2, btn3)
    return markup
def back_keyboard():
    markup = telebot.types.InlineKeyboardMarkup()
    btn = telebot.types.InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")
    markup.add(btn)
    return markup
def admin_keyboard(uid):
    markup = telebot.types.InlineKeyboardMarkup()
    btn = telebot.types.InlineKeyboardButton("↩️ Reply to User", callback_data=f"reply_{uid}")
    markup.add(btn)
    return markup
# ================= /START =================
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    name = message.from_user.first_name
    username = message.from_user.username
    user_data[uid] = {"name": name, "username": username}
    user_state[uid] = "home"
    text = f"👋 Hello {name}! Welcome to Support Bot. UID: {uid}"
    bot.send_message(message.chat.id, text, reply_markup=main_keyboard())
# ================= HELP =================
@bot.callback_query_handler(func=lambda call: call.data == "help")
def help_handler(call):
    bot.answer_callback_query(call.id)
    text = "ℹ️ Help: 1.Contact Support dabao 2.Photo bhejo 3.Admin reply karega"
    bot.send_message(call.message.chat.id, text, reply_markup=back_keyboard())
# ================= MY STATUS =================
@bot.callback_query_handler(func=lambda call: call.data == "my_status")
def status_handler(call):
    bot.answer_callback_query(call.id)
    uid = call.from_user.id
    state = user_state.get(uid, "home")
    text = f"📊 Status: {state} UID: {uid}"
    bot.send_message(call.message.chat.id, text, reply_markup=back_keyboard())
# ================= BACK MENU =================
@bot.callback_query_handler(func=lambda call: call.data == "back_menu")
def back_menu(call):
    bot.answer_callback_query(call.id)
    user_state[call.from_user.id] = "home"
    bot.send_message(call.message.chat.id, "👋 Main Menu", reply_markup=main_keyboard())
# ================= CONTACT SUPPORT =================
@bot.callback_query_handler(func=lambda call: call.data == "contact_support")
def contact_support(call):
    bot.answer_callback_query(call.id)
    uid = call.from_user.id
    user_state[uid] = "waiting_photo"
    bot.send_message(call.message.chat.id, "📸 Photo / Screenshot bhejo. Admin ko turant jayega.")
# ================= PHOTO HANDLER =================
@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    uid = message.from_user.id
    name = message.from_user.first_name
    username = message.from_user.username
    username_text = f"@{username}" if username else "No username"
    if user_state.get(uid) != "waiting_photo":
        bot.send_message(message.chat.id, "Pehle /start karke Contact Support dabao.")
        return
    user_state[uid] = "done"
    photo_id = message.photo[-1].file_id
    caption = f"📩 New Request User:{name} UID:{uid} Username:{username_text}"
    for admin in ADMIN_IDS:
        try:
            bot.send_photo(admin, photo_id, caption=caption, reply_markup=admin_keyboard(uid))
        except Exception as e:
            print(f"Error {e}")
    sent = bot.send_message(message.chat.id, "✅ Your message has been sent to support.")
    def delete_msg():
        time.sleep(10)
        try:
            bot.delete_message(message.chat.id, sent.message_id)
        except Exception:
            pass
    threading.Thread(target=delete_msg).start()
# ================= ADMIN REPLY =================
@bot.callback_query_handler(func=lambda call: call.data.startswith("reply_"))
def admin_reply_button(call):
    admin_id = call.from_user.id
    if admin_id not in ADMIN_IDS:
        bot.answer_callback_query(call.id, "Tu admin nahi hai!")
        return
    target_uid = int(call.data.split("_")[1])
    admin_reply_state[admin_id] = target_uid
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, f"✍️ User {target_uid} ko reply likh ke bhejo.")
# ================= TEXT HANDLER =================
@bot.message_handler(func=lambda m: True)
def handle_text(message):
    uid = message.from_user.id
    if uid in ADMIN_IDS and uid in admin_reply_state:
        target = admin_reply_state.pop(uid)
        try:
            bot.send_message(target, f"💬 Admin Reply: {message.text}")
            bot.send_message(message.chat.id, "✅ Reply bhej diya.")
        except Exception as e:
            bot.send_message(message.chat.id, f"❌ {e}")
        return
    if user_state.get(uid) == "waiting_photo":
        bot.send_message(message.chat.id, "📸 Photo bhejo, text se kaam nahi hoga.")
    else:
        bot.send_message(message.chat.id, "👋 /start dabao.")
# --- Extra Feature Line 1 - Bot Stable v190 ---
# --- Extra Feature Line 2 - Bot Stable v190 ---
# --- Extra Feature Line 3 - Bot Stable v190 ---
# --- Extra Feature Line 4 - Bot Stable v190 ---
# --- Extra Feature Line 5 - Bot Stable v190 ---
# --- Extra Feature Line 6 - Bot Stable v190 ---
# --- Extra Feature Line 7 - Bot Stable v190 ---
# --- Extra Feature Line 8 - Bot Stable v190 ---
# --- Extra Feature Line 9 - Bot Stable v190 ---
# --- Extra Feature Line 10 - Bot Stable v190 ---
# --- Extra Feature Line 11 - Bot Stable v190 ---
# --- Extra Feature Line 12 - Bot Stable v190 ---
# --- Extra Feature Line 13 - Bot Stable v190 ---
# --- Extra Feature Line 14 - Bot Stable v190 ---
# --- Extra Feature Line 15 - Bot Stable v190 ---
# --- Extra Feature Line 16 - Bot Stable v190 ---
# --- Extra Feature Line 17 - Bot Stable v190 ---
# --- Extra Feature Line 18 - Bot Stable v190 ---
# --- Extra Feature Line 19 - Bot Stable v190 ---
# --- Extra Feature Line 20 - Bot Stable v190 ---
# --- Extra Feature Line 21 - Bot Stable v190 ---
# --- Extra Feature Line 22 - Bot Stable v190 ---
# --- Extra Feature Line 23 - Bot Stable v190 ---
# --- Extra Feature Line 24 - Bot Stable v190 ---
# --- Extra Feature Line 25 - Bot Stable v190 ---
# --- Extra Feature Line 26 - Bot Stable v190 ---
# --- Extra Feature Line 27 - Bot Stable v190 ---
# --- Extra Feature Line 28 - Bot Stable v190 ---
# --- Extra Feature Line 29 - Bot Stable v190 ---
# --- Extra Feature Line 30 - Bot Stable v190 ---
# --- Extra Feature Line 31 - Bot Stable v190 ---
# --- Extra Feature Line 32 - Bot Stable v190 ---
# --- Extra Feature Line 33 - Bot Stable v190 ---
# --- Extra Feature Line 34 - Bot Stable v190 ---
# --- Extra Feature Line 35 - Bot Stable v190 ---
# --- Extra Feature Line 36 - Bot Stable v190 ---
# --- Extra Feature Line 37 - Bot Stable v190 ---
# --- Extra Feature Line 38 - Bot Stable v190 ---
# --- Extra Feature Line 39 - Bot Stable v190 ---
# --- Extra Feature Line 40 - Bot Stable v190 ---
# --- Extra Feature Line 41 - Bot Stable v190 ---
# --- Extra Feature Line 42 - Bot Stable v190 ---
# --- Extra Feature Line 43 - Bot Stable v190 ---
# --- Extra Feature Line 44 - Bot Stable v190 ---
# --- Extra Feature Line 45 - Bot Stable v190 ---
# --- Extra Feature Line 46 - Bot Stable v190 ---
# --- Extra Feature Line 47 - Bot Stable v190 ---
# --- Extra Feature Line 48 - Bot Stable v190 ---
# --- Extra Feature Line 49 - Bot Stable v190 ---
# --- Extra Feature Line 50 - Bot Stable v190 ---
# --- Extra Feature Line 51 - Bot Stable v190 ---
# --- Extra Feature Line 52 - Bot Stable v190 ---
# --- Extra Feature Line 53 - Bot Stable v190 ---
# --- Extra Feature Line 54 - Bot Stable v190 ---
# --- Extra Feature Line 55 - Bot Stable v190 ---
# --- Extra Feature Line 56 - Bot Stable v190 ---
# --- Extra Feature Line 57 - Bot Stable v190 ---
# --- Extra Feature Line 58 - Bot Stable v190 ---
# --- Extra Feature Line 59 - Bot Stable v190 ---
# --- Extra Feature Line 60 - Bot Stable v190 ---
# --- Extra Feature Line 61 - Bot Stable v190 ---
# --- Extra Feature Line 62 - Bot Stable v190 ---
# --- Extra Feature Line 63 - Bot Stable v190 ---
# --- Extra Feature Line 64 - Bot Stable v190 ---
# --- Extra Feature Line 65 - Bot Stable v190 ---
# --- Extra Feature Line 66 - Bot Stable v190 ---
print("Bot started...")
bot.delete_webhook(drop_pending_updates=True)
bot.infinity_polling()

import os
import time
import threading
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MY_ID_RAW = os.getenv("MY_ID", "8920643547,8504282924")
ADMIN_IDS = [int(x.strip()) for x in MY_ID_RAW.split(",") if x.strip().isdigit()]

bot = telebot.TeleBot(BOT_TOKEN)
user_data = {}

def main_menu():
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Common Problems 📋", callback_data="common"),
        InlineKeyboardButton("Change UID ✏️", callback_data="change_uid")
    )
    markup.add(InlineKeyboardButton("Contact support", callback_data="support"))
    return markup

def back_menu():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("Back ↩️", callback_data="back"))
    return markup

def auto_delete(chat_id, msg_id, delay=10):
    def _del():
        time.sleep(delay)
        try:
            bot.delete_message(chat_id, msg_id)
        except:
            pass
    threading.Thread(target=_del, daemon=True).start()

def send_sent_msg(chat_id):
    m = bot.send_message(chat_id, "Your message has been sent to support. They will contact you soon!")
    auto_delete(chat_id, m.message_id, 10)
    return m

def get_user_id_from_reply(msg):
    try:
        if msg.text and "ID:" in msg.text:
            return int(msg.text.split("ID:")[1].split("\n")[0].strip())
        if msg.caption and "ID:" in msg.caption:
            return int(msg.caption.split("ID:")[1].split("\n")[0].strip())
    except:
        pass
    return None

def forward_to_admins(user_id, uid, username, issue_text, content_type="text", file_id=None):
    header = f"🆕 New Support Request\n\nUID: {uid}\nUser: {username}\nID: {user_id}\nIssue: {issue_text}\n\n--- Reply karne ke liye is message pe Reply dabao ---"
    for admin in ADMIN_IDS:
        try:
            if content_type == "photo":
                bot.send_photo(admin, file_id, caption=header)
            elif content_type == "video":
                bot.send_video(admin, file_id, caption=header)
            elif content_type == "document":
                bot.send_document(admin, file_id, caption=header)
            else:
                bot.send_message(admin, header)
        except Exception as e:
            print(f"Admin {admin} ko nahi gaya: {e}")

@bot.message_handler(commands=['start'])
def start(message):
    user_data[message.chat.id] = {"uid": "", "state": "awaiting_uid"}
    bot.send_message(message.chat.id, "Welcome! 👋\nPlease enter your UID:", reply_markup=back_menu())

@bot.callback_query_handler(func=lambda c: True)
def buttons(call):
    chat_id = call.message.chat.id
    if call.data == "back":
        user_data[chat_id] = {"uid": user_data.get(chat_id, {}).get("uid", ""), "state": None}
        bot.send_message(chat_id, "Select an option:", reply_markup=main_menu())
    elif call.data == "change_uid":
        user_data[chat_id] = {"uid": "", "state": "awaiting_uid"}
        bot.send_message(chat_id, "Please enter your new UID:")
    elif call.data == "common":
        bot.send_message(chat_id, "Common Problems:\n\n1. Deposit not credited\n2. Withdrawal pending\n3. UID wrong\n4. Account login issue\n\nAgar inme se nahi hai to Contact support dabao.", reply_markup=main_menu())
    elif call.data == "support":
        user_data[chat_id] = {"uid": user_data.get(chat_id, {}).get("uid", ""), "state": "awaiting_issue"}
        bot.send_message(chat_id, "Please describe the issue you are experiencing:", reply_markup=back_menu())
    bot.answer_callback_query(call.id)

@bot.message_handler(content_types=['text'], func=lambda m: m.chat.id in ADMIN_IDS and m.reply_to_message is not None)
def admin_reply_text(message):
    user_id = get_user_id_from_reply(message.reply_to_message)
    if user_id:
        try:
            bot.send_message(user_id, f"Support Reply:\n\n{message.text}")
            m = bot.send_message(message.chat.id, "✅ Reply user ko bhej diya gaya")
            auto_delete(message.chat.id, m.message_id, 10)
        except Exception as e:
            bot.send_message(message.chat.id, f"❌ Nahi gaya: {e}")
    else:
        bot.send_message(message.chat.id, "❌ Is message pe Reply dabake likho, direct mat likho.")

@bot.message_handler(content_types=['photo', 'video', 'document'], func=lambda m: m.chat.id in ADMIN_IDS)
def admin_reply_media(message):
    if not message.reply_to_message:
        bot.send_message(message.chat.id, "❌ Photo/Video pe Reply dabake bhejo.")
        return
    user_id = get_user_id_from_reply(message.reply_to_message)
    if not user_id:
        return
    try:
        cap = message.caption if message.caption else ""
        if message.content_type == 'photo':
            bot.send_photo(user_id, message.photo[-1].file_id, caption=cap)
        elif message.content_type == 'video':
            bot.send_video(user_id, message.video.file_id, caption=cap)
        elif message.content_type == 'document':
            bot.send_document(user_id, message.document.file_id, caption=cap)
        m = bot.send_message(message.chat.id, "✅ Photo/Video user ko bhej diya gaya")
        auto_delete(message.chat.id, m.message_id, 10)
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Nahi gaya: {e}")

@bot.message_handler(content_types=['text'])
def user_text(message):
    if message.chat.id in ADMIN_IDS:
        return
    data = user_data.get(message.chat.id, {"uid": "", "state": None})
    state = data.get("state")
    if state == "awaiting_uid":
        data["uid"] = message.text.strip()
        data["state"] = None
        user_data[message.chat.id] = data
        bot.send_message(message.chat.id, f"Your UID : {data['uid']}\n\nIf you need any further assistance, please choose an option below:", reply_markup=main_menu())
    elif state == "awaiting_issue":
        uid = data.get("uid", "N/A")
        username = f"@{message.from_user.username}" if message.from_user.username else "No username"
        forward_to_admins(message.chat.id, uid, username, message.text, "text")
        send_sent_msg(message.chat.id)
        data["state"] = None
        user_data[message.chat.id] = data
    else:
        bot.send_message(message.chat.id, "Please press /start to begin.", reply_markup=main_menu())

@bot.message_handler(content_types=['photo', 'video', 'document'])
def user_media(message):
    if message.chat.id in ADMIN_IDS:
        return
    data = user_data.get(message.chat.id, {"uid": "", "state": None})
    uid = data.get("uid", "N/A")
    username = f"@{message.from_user.username}" if message.from_user.username else "No username"
    caption = message.caption if message.caption else "Photo/Video bheja hai"
    if message.content_type == 'photo':
        forward_to_admins(message.chat.id, uid, username, caption, "photo", message.photo[-1].file_id)
    elif message.content_type == 'video':
        forward_to_admins(message.chat.id, uid, username, caption, "video", message.video.file_id)
    elif message.content_type == 'document':
        forward_to_admins(message.chat.id, uid, username, caption, "document", message.document.file_id)
    send_sent_msg(message.chat.id)
    data["state"] = None
    user_data[message.chat.id] = data

print("Bot started...")
bot.infinity_polling()

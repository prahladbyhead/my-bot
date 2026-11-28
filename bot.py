import os
import telebot
import threading
import time
from flask import Flask
# ===== FLASK - RENDER FREE WEB SERVICE KE LIYE PORT =====
app = Flask(__name__)
@app.route('/')
def home():
    return 'Bot is Live - FREE Web Service'
def run_flask():
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
threading.Thread(target=run_flask, daemon=True).start()
# ===== CONFIG =====
BOT_TOKEN = os.environ.get('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)
ADMIN_IDS = [8920643547, 8504282924]
user_state = {}
admin_reply_state = {}
user_data = {}
# ===== KEYBOARDS =====
def main_keyboard():
    m = telebot.types.InlineKeyboardMarkup()
    m.add(telebot.types.InlineKeyboardButton('📩 Contact Support', callback_data='contact_support'))
    m.add(telebot.types.InlineKeyboardButton('ℹ️ Help', callback_data='help'), telebot.types.InlineKeyboardButton('📊 My Status', callback_data='my_status'))
    return m
def back_keyboard():
    m = telebot.types.InlineKeyboardMarkup()
    m.add(telebot.types.InlineKeyboardButton('🔙 Back to Menu', callback_data='back_menu'))
    return m
def admin_keyboard(uid):
    m = telebot.types.InlineKeyboardMarkup()
    m.add(telebot.types.InlineKeyboardButton('↩️ Reply to User', callback_data=f'reply_{uid}'))
    return m
def auto_delete(chat_id, msg_id):
    time.sleep(10)
    try:
        bot.delete_message(chat_id, msg_id)
    except Exception:
        pass
# ===== /START =====
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    name = message.from_user.first_name
    user_data[uid] = {'name': name, 'username': message.from_user.username}
    user_state[uid] = 'home'
    bot.send_message(message.chat.id, f'👋 Hello {name}! Welcome to Support Bot.\n\nPhoto, Video ya Text bhejo - Admin ko jayega.\nUID: {uid}', reply_markup=main_keyboard())
# ===== HELP =====
@bot.callback_query_handler(func=lambda c: c.data == 'help')
def help_h(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, 'ℹ️ Help:\n1. Contact Support dabao\n2. Photo / Video / Text bhejo\n3. Admin reply karega\n4. Sent wala msg 10 sec me auto delete hoga', reply_markup=back_keyboard())
# ===== MY STATUS =====
@bot.callback_query_handler(func=lambda c: c.data == 'my_status')
def status_h(call):
    bot.answer_callback_query(call.id)
    uid = call.from_user.id
    bot.send_message(call.message.chat.id, f'📊 Status: {user_state.get(uid, "home")}\nUID: {uid}', reply_markup=back_keyboard())
# ===== BACK =====
@bot.callback_query_handler(func=lambda c: c.data == 'back_menu')
def back_h(call):
    bot.answer_callback_query(call.id)
    user_state[call.from_user.id] = 'home'
    bot.send_message(call.message.chat.id, '👋 Main Menu', reply_markup=main_keyboard())
# ===== CONTACT SUPPORT =====
@bot.callback_query_handler(func=lambda c: c.data == 'contact_support')
def contact_h(call):
    bot.answer_callback_query(call.id)
    user_state[call.from_user.id] = 'waiting_support'
    bot.send_message(call.message.chat.id, '📩 Ab Photo / Video / Text kuch bhi bhejo. Admin ko turant jayega.')
# ===== PHOTO =====
@bot.message_handler(content_types=['photo'])
def photo_h(message):
    uid = message.from_user.id
    name = message.from_user.first_name
    uname = f'@{message.from_user.username}' if message.from_user.username else 'No username'
    if user_state.get(uid) != 'waiting_support':
        bot.send_message(message.chat.id, 'Pehle /start karke Contact Support dabao.')
        return
    user_state[uid] = 'done'
    cap = f'📩 PHOTO Request\nUser: {name}\nUID: {uid}\nUsername: {uname}'
    for admin in ADMIN_IDS:
        try:
            bot.send_photo(admin, message.photo[-1].file_id, caption=cap, reply_markup=admin_keyboard(uid))
        except Exception as e:
            print(e)
    s = bot.send_message(message.chat.id, '✅ Your message has been sent to support.')
    threading.Thread(target=auto_delete, args=(message.chat.id, s.message_id), daemon=True).start()
# ===== VIDEO =====
@bot.message_handler(content_types=['video'])
def video_h(message):
    uid = message.from_user.id
    name = message.from_user.first_name
    uname = f'@{message.from_user.username}' if message.from_user.username else 'No username'
    if user_state.get(uid) != 'waiting_support':
        bot.send_message(message.chat.id, 'Pehle /start karke Contact Support dabao.')
        return
    user_state[uid] = 'done'
    cap = f'🎥 VIDEO Request\nUser: {name}\nUID: {uid}\nUsername: {uname}'
    for admin in ADMIN_IDS:
        try:
            bot.send_video(admin, message.video.file_id, caption=cap, reply_markup=admin_keyboard(uid))
        except Exception as e:
            print(e)
    s = bot.send_message(message.chat.id, '✅ Your message has been sent to support.')
    threading.Thread(target=auto_delete, args=(message.chat.id, s.message_id), daemon=True).start()
# ===== ADMIN REPLY BUTTON =====
@bot.callback_query_handler(func=lambda c: c.data.startswith('reply_'))
def admin_btn(call):
    admin_id = call.from_user.id
    if admin_id not in ADMIN_IDS:
        bot.answer_callback_query(call.id, 'Tu admin nahi hai!')
        return
    target = int(call.data.split('_')[1])
    admin_reply_state[admin_id] = target
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, f'✍️ User {target} ko reply likh ke bhejo - Text / Photo / Video kuch bhi.')
# ===== ADMIN PHOTO REPLY =====
@bot.message_handler(content_types=['photo'], func=lambda m: m.from_user.id in ADMIN_IDS and m.from_user.id in admin_reply_state)
def admin_photo(message):
    target = admin_reply_state.pop(message.from_user.id)
    try:
        bot.send_photo(target, message.photo[-1].file_id, caption=f'💬 Admin Reply: {message.caption or ""}')
        bot.send_message(message.chat.id, '✅ Photo reply bhej diya.')
    except Exception as e:
        bot.send_message(message.chat.id, f'❌ {e}')
# ===== ADMIN VIDEO REPLY =====
@bot.message_handler(content_types=['video'], func=lambda m: m.from_user.id in ADMIN_IDS and m.from_user.id in admin_reply_state)
def admin_video(message):
    target = admin_reply_state.pop(message.from_user.id)
    try:
        bot.send_video(target, message.video.file_id, caption=f'💬 Admin Reply: {message.caption or ""}')
        bot.send_message(message.chat.id, '✅ Video reply bhej diya.')
    except Exception as e:
        bot.send_message(message.chat.id, f'❌ {e}')
# ===== TEXT - USER + ADMIN =====
@bot.message_handler(func=lambda m: True)
def text_h(message):
    uid = message.from_user.id
    if uid in ADMIN_IDS and uid in admin_reply_state:
        target = admin_reply_state.pop(uid)
        try:
            bot.send_message(target, f'💬 Admin Reply: {message.text}')
            bot.send_message(message.chat.id, '✅ Reply bhej diya.')
        except Exception as e:
            bot.send_message(message.chat.id, f'❌ {e}')
        return
    if user_state.get(uid) == 'waiting_support':
        user_state[uid] = 'done'
        name = message.from_user.first_name
        uname = f'@{message.from_user.username}' if message.from_user.username else 'No username'
        cap = f'💬 TEXT Request\nUser: {name}\nUID: {uid}\nUsername: {uname}\n\nMsg: {message.text}'
        for admin in ADMIN_IDS:
            try:
                bot.send_message(admin, cap, reply_markup=admin_keyboard(uid))
            except Exception as e:
                print(e)
        s = bot.send_message(message.chat.id, '✅ Your message has been sent to support.')
        threading.Thread(target=auto_delete, args=(message.chat.id, s.message_id), daemon=True).start()
    else:
        bot.send_message(message.chat.id, '👋 /start dabao.')
# --- FINAL v190 - Photo Video Text AutoDelete - Line 1 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 2 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 3 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 4 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 5 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 6 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 7 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 8 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 9 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 10 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 11 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 12 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 13 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 14 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 15 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 16 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 17 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 18 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 19 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 20 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 21 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 22 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 23 ---
# --- FINAL v190 - Photo Video Text AutoDelete - Line 24 ---
print('Bot started...')
bot.delete_webhook(drop_pending_updates=True)
bot.infinity_polling()

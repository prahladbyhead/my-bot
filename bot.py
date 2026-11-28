import os
import telebot
import threading
import time
from flask import Flask
# ===== FLASK - FREE WEB SERVICE KE LIYE =====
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
user_cat = {}
admin_reply_state = {}
user_data = {}
# ===== KEYBOARDS =====
def main_keyboard():
    m = telebot.types.InlineKeyboardMarkup()
    m.add(telebot.types.InlineKeyboardButton('💸 Withdrawal', callback_data='cat_withdrawal'))
    m.add(telebot.types.InlineKeyboardButton('💰 Deposit', callback_data='cat_deposit'))
    m.add(telebot.types.InlineKeyboardButton('📩 Other Issues', callback_data='cat_other'))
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
def sent_msg(chat_id):
    s = bot.send_message(chat_id, '✅ Your message has been sent to support.')
    threading.Thread(target=auto_delete, args=(chat_id, s.message_id), daemon=True).start()
# ===== /START =====
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    user_data[uid] = {'name': message.from_user.first_name, 'username': message.from_user.username}
    user_state[uid] = 'home'
    bot.send_message(message.chat.id, f'👋 Hello {message.from_user.first_name}!\n\nKya issue hai? Select karo:\n💸 Withdrawal\n💰 Deposit\n📩 Other Issues\n\nUID: {uid}', reply_markup=main_keyboard())
# ===== HELP / STATUS / BACK =====
@bot.callback_query_handler(func=lambda c: c.data == 'help')
def help_h(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, 'ℹ️ Help:\n1. Withdrawal / Deposit / Other dabao\n2. Photo / Video / Text bhejo\n3. Admin reply karega\n4. Sent msg 10 sec me delete hoga', reply_markup=back_keyboard())
@bot.callback_query_handler(func=lambda c: c.data == 'my_status')
def status_h(call):
    bot.answer_callback_query(call.id)
    uid = call.from_user.id
    bot.send_message(call.message.chat.id, f'📊 Status: {user_state.get(uid, "home")}\nCategory: {user_cat.get(uid, "-")}\nUID: {uid}', reply_markup=back_keyboard())
@bot.callback_query_handler(func=lambda c: c.data == 'back_menu')
def back_h(call):
    bot.answer_callback_query(call.id)
    user_state[call.from_user.id] = 'home'
    bot.send_message(call.message.chat.id, '👋 Main Menu - Issue select karo', reply_markup=main_keyboard())
# ===== CATEGORY SELECT - WITHDRAWAL / DEPOSIT / OTHER =====
@bot.callback_query_handler(func=lambda c: c.data.startswith('cat_'))
def cat_h(call):
    bot.answer_callback_query(call.id)
    uid = call.from_user.id
    cat = call.data.replace('cat_', '').upper()
    user_cat[uid] = cat
    user_state[uid] = 'waiting_support'
    label = {'WITHDRAWAL': '💸 Withdrawal', 'DEPOSIT': '💰 Deposit', 'OTHER': '📩 Other Issues'}.get(cat, cat)
    bot.send_message(call.message.chat.id, f'{label} select kiya ✅\n\nAb Photo / Video / Text bhejo. Admin ko turant jayega.')
# ===== PHOTO =====
@bot.message_handler(content_types=['photo'])
def photo_h(message):
    uid = message.from_user.id
    if user_state.get(uid) != 'waiting_support':
        bot.send_message(message.chat.id, 'Pehle /start karke Withdrawal / Deposit / Other dabao.')
        return
    user_state[uid] = 'done'
    name = message.from_user.first_name
    uname = f'@{message.from_user.username}' if message.from_user.username else 'No username'
    cat = user_cat.get(uid, 'OTHER')
    cap = f'📩 {cat} - PHOTO\nUser: {name}\nUID: {uid}\nUsername: {uname}'
    for admin in ADMIN_IDS:
        try:
            bot.send_photo(admin, message.photo[-1].file_id, caption=cap, reply_markup=admin_keyboard(uid))
        except Exception as e:
            print(e)
    sent_msg(message.chat.id)
# ===== VIDEO =====
@bot.message_handler(content_types=['video'])
def video_h(message):
    uid = message.from_user.id
    if user_state.get(uid) != 'waiting_support':
        bot.send_message(message.chat.id, 'Pehle /start karke Withdrawal / Deposit / Other dabao.')
        return
    user_state[uid] = 'done'
    name = message.from_user.first_name
    uname = f'@{message.from_user.username}' if message.from_user.username else 'No username'
    cat = user_cat.get(uid, 'OTHER')
    cap = f'🎥 {cat} - VIDEO\nUser: {name}\nUID: {uid}\nUsername: {uname}'
    for admin in ADMIN_IDS:
        try:
            bot.send_video(admin, message.video.file_id, caption=cap, reply_markup=admin_keyboard(uid))
        except Exception as e:
            print(e)
    sent_msg(message.chat.id)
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
    bot.send_message(call.message.chat.id, f'✍️ User {target} ko reply bhejo - Text / Photo / Video kuch bhi.')
# ===== ADMIN PHOTO / VIDEO REPLY =====
@bot.message_handler(content_types=['photo'], func=lambda m: m.from_user.id in ADMIN_IDS and m.from_user.id in admin_reply_state)
def admin_photo(message):
    target = admin_reply_state.pop(message.from_user.id)
    try:
        bot.send_photo(target, message.photo[-1].file_id, caption=f'💬 Admin Reply: {message.caption or ""}')
        bot.send_message(message.chat.id, '✅ Photo reply bhej diya.')
    except Exception as e:
        bot.send_message(message.chat.id, f'❌ {e}')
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
        cat = user_cat.get(uid, 'OTHER')
        cap = f'💬 {cat} - TEXT\nUser: {name}\nUID: {uid}\nUsername: {uname}\n\nMsg: {message.text}'
        for admin in ADMIN_IDS:
            try:
                bot.send_message(admin, cap, reply_markup=admin_keyboard(uid))
            except Exception as e:
                print(e)
        sent_msg(message.chat.id)
    else:
        bot.send_message(message.chat.id, '👋 /start dabao - Withdrawal / Deposit / Other select karo.')
# --- FINAL v190 - Withdrawal Deposit Other - Line 1 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 2 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 3 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 4 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 5 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 6 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 7 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 8 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 9 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 10 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 11 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 12 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 13 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 14 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 15 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 16 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 17 ---
# --- FINAL v190 - Withdrawal Deposit Other - Line 18 ---
print('Bot started...')
bot.delete_webhook(drop_pending_updates=True)
bot.infinity_polling()

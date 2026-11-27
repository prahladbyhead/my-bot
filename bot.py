import os
from flask import Flask
import threading
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, CommandHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = os.getenv("TOKEN")
MY_ID = 8920643547
users = {}

web_app = Flask(__name__)
@web_app.route("/")
def home():
    return "Bot Chal Raha Hai"

def run_web():
    web_app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["step"] = "wait_uid"
    await update.message.reply_text("Hello dear, before starting please send your UID")

async def show_menu(update_msg, uid):
    keyboard = [
        [InlineKeyboardButton("Common Problems 📋", callback_data="common")],
        [InlineKeyboardButton("Change UID ✏️", callback_data="change_uid")],
        [InlineKeyboardButton("Contact support", callback_data="contact")],
    ]
    await update_msg.reply_text(f"Your UID : {uid}\n\nSelect your issue:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data == "change_uid":
        context.user_data["step"] = "wait_uid"
        await query.message.reply_text("Ok, apna naya UID bhejo")
    elif data == "common":
        keyboard = [
            [InlineKeyboardButton("💰 Deposit", callback_data="Deposit")],
            [InlineKeyboardButton("🏦 Withdraw", callback_data="Withdraw")],
            [InlineKeyboardButton("❓ Other Issue", callback_data="Other Issue")],
            [InlineKeyboardButton("Back 🔙", callback_data="back_menu")],
        ]
        await query.message.reply_text("Select your issue:", reply_markup=InlineKeyboardMarkup(keyboard))
elif data == "back_menu":
        uid = context.user_data.get("uid", "")
        await show_menu(query.message, uid)
    elif data in ["Deposit", "Withdraw", "Other Issue", "contact"]:
        context.user_data["category"] = data
        context.user_data["step"] = "wait_issue"
        keyboard = [[InlineKeyboardButton("Back 🔙", callback_data="back_menu")]]
        await query.message.reply_text("Please describe your issue:", reply_markup=InlineKeyboardMarkup(keyboard))

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == MY_ID:
        if update.message.reply_to_message:
            reply_id = update.message.reply_to_message.message_id
            if reply_id in users:
                target = users[reply_id]
                await context.bot.send_message(chat_id=target, text=update.message.text)
                await update.message.reply_text("Ho gaya bhai, usi ko bhej diya")
                return
        return
    step = context.user_data.get("step", "wait_uid")
    msg = update.message.text
    if step == "wait_uid":
        context.user_data["uid"] = msg
        context.user_data["step"] = "menu"
        await show_menu(update.message, msg)
        return
    if step == "wait_issue":
        uid = context.user_data.get("uid", "No UID")
        category = context.user_data.get("category", "Contact Support")
        naam = update.effective_user.first_name
        sent = await context.bot.send_message(chat_id=MY_ID, text=f"New Issue\nName: {naam}\nUID: {uid}\nCategory: {category}\nMsg: {msg}")
        users[sent.message_id] = update.effective_user.id
        context.user_data["step"] = "done"
        await update.message.reply_text("Your message has been sent to support")
        return
    await update.message.reply_text("Pehle /start karke apna UID bhejo")

async def reply_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != MY_ID:
        return
    if len(context.args) < 2:
        await update.message.reply_text("Aise bhejo:\n/reply 123456 hello")
        return
    target = int(context.args[0])
    msg = " ".join(context.args[1:])
    await context.bot.send_message(chat_id=target, text=msg)
    await update.message.reply_text("Ho gaya bhai, usi ko bhej diya")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("reply", reply_cmd))
app.add_handler(CallbackQueryHandler(button_click))
app.add_handler(MessageHandler(filters.TEXT, handle))
print("Bot Chal Gaya Bhai")
threading.Thread(target=run_web, daemon=True).start()
app.run_polling()

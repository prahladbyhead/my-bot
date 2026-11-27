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
            [InlineKeyboardButton("💰 Deposit", callback_data

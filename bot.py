import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, filters, ContextTypes, CommandHandler, CallbackQueryHandler

TOKEN = os.getenv("TOKEN")
MY_ID = 8920643547
users = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["step"] = "wait_uid"
    await update.message.reply_text("Hello dear, before we proceed to your concern, can i have your UID number ?")

async def show_menu(update_msg, uid):
    keyboard = [
        [InlineKeyboardButton("Common Problems 📋", callback_data="common")],
        [InlineKeyboardButton("Change UID ✏️", callback_data="change_uid")],
        [InlineKeyboardButton("Contact support", callback_data="contact")],
    ]
    await update_msg.reply_text(f"Your UID : {uid}\n\nSelect a common issue or contact support for further assistance:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data == "change_uid":
        context.user_data["step"] = "wait_uid"
        await query.message.reply_text("Ok, apna naya UID bhejo:")
    elif data == "common":
        keyboard = [
            [InlineKeyboardButton("💰 Deposit", callback_data="Deposit")],
            [InlineKeyboardButton("🏦 Withdraw", callback_data="Withdraw")],
            [InlineKeyboardButton("❓ Other Issue", callback_data="Other Issue")],
            [InlineKeyboardButton("Back ↩️", callback_data="back_menu")],
        ]
        await query.message.reply_text("Select your issue:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "back_menu":
        uid = context.user_data.get("uid", "")
        await show_menu(query.message, uid)
    elif data in ["Deposit", "Withdraw", "Other Issue", "contact"]:
        context.user_data["category"] = "Contact Support" if data == "contact" else data
        context.user_data["step"] = "wait_issue"
        keyboard = [[InlineKeyboardButton("Back ↩️", callback_data="back_menu")]]
        await query.message.reply_text("Please describe the issue you are experiencing:", reply_markup=InlineKeyboardMarkup(keyboard))

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == MY_ID:
        if update.message.reply_to_message:
            reply_id = update.message.reply_to_message.message_id
            if reply_id in users:
                target = users[reply_id]
                await context.bot.send_message(chat_id=target, text=f"{update.message.text}")
                await update.message.reply_text("Ho gaya bhai, usi bande ko bhej diya ✅")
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
        sent = await context.bot.send_message(chat_id=MY_ID, text=f"{category} Issue:\nUID: {uid}\n{naam} ne bola:\n{msg}\n\nID: {update.effective_user.id}")
        users[sent.message_id] = update.effective_user.id
        context.user_data["step"] = "done"
        await update.message.reply_text("Your message has been sent to support.\nThey will contact you soon!")
        return
    await update.message.reply_text("Pehle /start karke apna UID bhejo bhai.")

async def reply_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != MY_ID:
        return
    if len(context.args) < 2:
        await update.message.reply_text("Aise bhejo:\n/reply ID message")
        return
    target = int(context.args[0])
    msg = " ".join(context.args[1:])
    await context.bot.send_message(chat_id=target, text=f"{msg}")
    await update.message.reply_text("Ho gaya bhai, usi bande ko bhej diya ✅")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("reply", reply_cmd))
app.add_handler(CallbackQueryHandler(button_click))
app.add_handler(MessageHandler(filters.TEXT, handle))
print("Bot Chal Gaya Bhai")
app.run_polling()

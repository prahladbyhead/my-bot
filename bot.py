import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
MY_ID = int(os.environ.get("MY_ID", "0"))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("Common Problem", callback_data="common")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Welcome! Choose your problem:", reply_markup=reply_markup)
    async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data == "common":
        keyboard = [[InlineKeyboardButton("Deposit", callback_data="Deposit")], [InlineKeyboardButton("Withdraw", callback_data="Withdraw")], [InlineKeyboardButton("Other Issue", callback_data="Other Issue")], [InlineKeyboardButton("Contact", callback_data="contact")]]
        await query.edit_message_text("Select your issue:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "back_menu":
        keyboard = [[InlineKeyboardButton("Common Problem", callback_data="common")]]
        await query.edit_message_text("Welcome! Choose your problem:", reply_markup=InlineKeyboardMarkup(keyboard))
            elif data in ["Deposit", "Withdraw", "Other Issue", "contact"]:
        context.user_data["issue"] = data
        context.user_data["step"] = "wait_uid"
        await query.edit_message_text("Please send your UID:")
    elif data == "back":
        context.user_data.clear()
        await query.edit_message_text("Cancelled. Send /start to start again.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == MY_ID:
        return
    if update.message.text == "/start":
        return
            step = context.user_data.get("step", "wait_uid")
    msg = update.message.text
    if step == "wait_uid":
        context.user_data["uid"] = msg
        context.user_data["step"] = "wait_issue"
        await update.message.reply_text("Now describe your issue in detail:")
    elif step == "wait_issue":
        uid = context.user_data.get("uid", "No UID")
        issue = context.user_data.get("issue", "General")
        text = f"New Issue\nIssue: {issue}\nUID: {uid}\nMessage: {msg}\nFrom: @{update.effective_user.username}"
        await context.bot.send_message(chat_id=MY_ID, text=text)
        await update.message.reply_text("Your issue has been sent. We will contact you soon.")
        context.user_data.clear()

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == MY_ID:
        return
    uid = context.user_data.get("uid", "No UID")
    issue = context.user_data.get("issue", "General")
    caption = update.message.caption or "Photo sent"
    await context.bot.send_photo(chat_id=MY_ID, photo=update.message.photo[-1].file_id, caption=f"New Photo\nIssue: {issue}\nUID: {uid}\nCaption: {caption}\nFrom: @{update.effective_user.username}")
    await update.message.reply_text("Photo sent. We will contact you soon.")
    context.user_data.clear()

async def admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != MY_ID:
        return
    text = update.message.text
    if not text.startswith("/reply"):
        return
    try:
        parts = text.split(" ", 2)
        target_uid = int(parts[1])
        msg = parts[2]
        await context.bot.send_message(chat_id=target_uid, text=f"Admin Reply: {msg}")
        await update.message.reply_text("Reply sent!")
    except:
        await update.message.reply_text("Use: /reply USER_ID your message")
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(CommandHandler("reply", admin_reply))
        back_btn = InlineKeyboardMarkup([[InlineKeyboardButton("Back", callback_data="back_menu")]])
        await query.edit_message_text("Please send your UID:", reply_markup=back_btn)

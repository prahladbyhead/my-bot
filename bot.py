import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ.get("BOT_TOKEN")
MY_ID = int(os.environ.get("MY_ID", "0"))

# ---------- KEYBOARDS ----------

def main_menu():
    keyboard = [
        [InlineKeyboardButton("Common Problem", callback_data="common")],
        [InlineKeyboardButton("Deposit Issue", callback_data="Deposit")],
        [InlineKeyboardButton("Withdraw Issue", callback_data="Withdraw")],
        [InlineKeyboardButton("Other Help", callback_data="other")],
    ]
    return InlineKeyboardMarkup(keyboard)

def common_menu():
    keyboard = [
        [InlineKeyboardButton("Deposit", callback_data="Deposit")],
        [InlineKeyboardButton("Withdraw", callback_data="Withdraw")],
        [InlineKeyboardButton("Account Problem", callback_data="account")],
        [InlineKeyboardButton("Payment Not Received", callback_data="payment")],
        [InlineKeyboardButton("Back", callback_data="back_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)

def back_button():
    keyboard = [[InlineKeyboardButton("Back to Menu", callback_data="back_menu")]]
    return InlineKeyboardMarkup(keyboard)

def confirm_menu():
    keyboard = [
        [InlineKeyboardButton("Yes, Send to Admin", callback_data="confirm_yes")],
        [InlineKeyboardButton("Cancel", callback_data="cancel")],
    ]
    return InlineKeyboardMarkup(keyboard)

# ---------- START ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["step"] = "menu"
    await update.message.reply_text(
        "Welcome! 👋\n\nChoose your problem:",
        reply_markup=main_menu()
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Use /start to open menu again.",
        reply_markup=main_menu()
    )

# ---------- BUTTON HANDLER ----------

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "back_menu":
        context.user_data.clear()
        context.user_data["step"] = "menu"
        await query.edit_message_text(
            "Welcome! 👋\n\nChoose your problem:",
            reply_markup=main_menu()
        )
        return

    if data == "common":
        context.user_data["step"] = "common"
        await query.edit_message_text(
            "Select your issue:",
            reply_markup=common_menu()
        )
        return

    if data in ["Deposit", "Withdraw", "account", "payment", "other"]:
        context.user_data["issue"] = data
        context.user_data["step"] = "waiting_details"
        await query.edit_message_text(
            f"You selected: {data}\n\n"
            "Ab apni details bhejo:\n"
            "1. Name\n"
            "2. Amount\n"
            "3. UTR / Transaction ID\n\n"
            "Example:\nPrahlad, 500, UTR123456",
            reply_markup=back_button()
        )
        return

    if data == "confirm_yes":
        issue = context.user_data.get("issue", "Unknown")
        details = context.user_data.get("details", "No details")
        user = query.from_user
        text = (
            f"🔔 NEW REQUEST\n\n"
            f"Issue: {issue}\n"
            f"From: {user.first_name} (@{user.username})\n"
            f"User ID: {user.id}\n"
            f"Details:\n{details}"
        )
        try:
            await context.bot.send_message(chat_id=MY_ID, text=text)
        except Exception as e:
            print(f"Admin send failed: {e}")
        context.user_data.clear()
        await query.edit_message_text(
            "Done! ✅\nYour request Admin ko bhej di gayi hai.\nAdmin jaldi contact karega.",
            reply_markup=back_button()
        )
        return

    if data == "cancel":
        context.user_data.clear()
        await query.edit_message_text(
            "Cancelled. ❌\nDobara shuru karne ke liye /start dabao.",
            reply_markup=main_menu()
        )
        return

# ---------- MESSAGE HANDLER ----------

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step", "menu")
    text = update.message.text

    if step != "waiting_details":
        await update.message.reply_text(
            "Pehle /start dabake option choose karo.",
            reply_markup=main_menu()
        )
        return

    context.user_data["details"] = text
    context.user_data["step"] = "confirm"
    issue = context.user_data.get("issue", "Unknown")
    await update.message.reply_text(
        f"Confirm karo:\n\nIssue: {issue}\nDetails: {text}\n\nAdmin ko bheju?",
        reply_markup=confirm_menu()
    )

# ---------- MAIN ----------

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()

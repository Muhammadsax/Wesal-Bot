# app.py
import logging
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

# Import your bot handlers and configuration
from config import TELEGRAM_BOT_TOKEN
from handlers import start_command, handle_callback

# Set up logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# --- Telegram Bot Setup ---
application = (
    Application.builder()
    .token(TELEGRAM_BOT_TOKEN)
    .build()
)

# Register handlers
application.add_handler(CommandHandler("start", start_command))
application.add_handler(CallbackQueryHandler(handle_callback))

# --- Flask Routes ---
@app.route("/")
def hello_world():
    return "Hello from Wessal Bot Backend!"

@app.route("/set_webhook")
async def set_webhook():
    """
    Run this route once to tell Telegram where to send updates.
    Example: https://your-domain.com/set_webhook
    """
    # Replace 'YOUR_URL' with your actual public HTTPS URL (e.g., from ngrok)
    webhook_url = "https://YOUR_PUBLIC_URL_HERE/telegram"
    async with application:
        await application.bot.set_webhook(url=webhook_url)
    return f"Webhook set to {webhook_url}"

@app.route("/telegram", methods=["POST"])
async def telegram_webhook():
    """Handle incoming Telegram updates."""
    if not application.running:
         await application.initialize()
         await application.start()

    try:
        update = Update.de_json(request.get_json(force=True), application.bot)
        await application.process_update(update)
    except Exception as e:
        logger.error(f"Error processing update: {e}")

    return "ok"

if __name__ == "__main__":
    app.run(port=5000)
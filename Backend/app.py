# app.py
import logging
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

# Import your bot handlers and configuration
from config import TELEGRAM_BOT_TOKEN
from database.db_handler import db_handler # Import db_handler to ensure it's initialized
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

# Import and start the scheduler
from services.scheduler import scheduler_instance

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
    # ملاحظة: يجب أن يبدأ الرابط بـ https وأن يكون متاحاً للإنترنت (استخدم ngrok)
    # مثال: https://a1b2-c3d4.ngrok-free.app/telegram
    public_url = "https://YOUR_NGROK_URL_HERE" 
    webhook_url = f"{public_url}/telegram"
    
    async with application:
        await application.bot.set_webhook(url=webhook_url)
    return f"Webhook set to {webhook_url}"

@app.route("/telegram", methods=["POST"])
async def telegram_webhook():
    """Handle incoming Telegram updates."""
    try:
        if not application.running: # Check if application is not running before initializing
             await application.initialize()
             await application.start()

        update = Update.de_json(request.get_json(force=True), application.bot)
        await application.process_update(update)
    except Exception as e:
        logger.error(f"Error processing update: {e}")

    return "ok"

if __name__ == "__main__":
    print("--- 🚀 بوت وصال قيد التشغيل الآن بنظام Polling ---")
    
    # 1. بدء المجدول الزمني (لإرسال الرسائل الصباحية والليلية)
    try:
        scheduler_instance.start(application)
        print("✅ تم تفعيل المجدول الزمني بنجاح.")
    except Exception as e:
        print(f"⚠️ فشل بدء المجدول: {e}")

    # 2. تشغيل البوت مباشرة
    print("📡 البوت متصل الآن بخوادم تليجرام... جرب أرسل /start")
    application.run_polling()
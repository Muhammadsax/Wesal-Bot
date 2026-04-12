# main.py
import logging
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

# استيراد المعالجات والإعدادات
from config import TELEGRAM_BOT_TOKEN
from database.db_handler import db_handler
from handlers import start_command, handle_callback

# إعداد السجلات
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# --- إعداد بوت تليجرام ---
application = (
    Application.builder()
    .token(TELEGRAM_BOT_TOKEN)
    .build()
)

# استيراد وبدء المجدول الزمني
from services.scheduler import scheduler_instance

# تسجيل المعالجات
application.add_handler(CommandHandler("start", start_command))
application.add_handler(CallbackQueryHandler(handle_callback))

# --- Flask Routes ---
@app.route("/")
def hello_world():
    return "Hello from Wessal Bot Backend!"

@app.route("/set_webhook")
async def set_webhook():
    public_url = "https://YOUR_NGROK_URL_HERE" # تأكد من تحديث هذا الرابط عند الاستخدام
    webhook_url = f"{public_url}/telegram"
    
    async with application:
        await application.bot.set_webhook(url=webhook_url)
    return f"Webhook set to {webhook_url}"

@app.route("/telegram", methods=["POST"])
async def telegram_webhook():
    """التعامل مع التحديثات القادمة من تليجرام عبر Webhook."""
    try:
        if not application.running:
             await application.initialize()
             await application.start()

        update = Update.de_json(request.get_json(force=True), application.bot)
        await application.process_update(update)
    except Exception as e:
        logger.error(f"Error processing update: {e}")

    return "ok"

if __name__ == "__main__":
    print("--- 🚀 بوت وصال قيد التشغيل الآن ---")
    
    # بدء المجدول الزمني
    try:
        scheduler_instance.start(application)
        print("✅ تم تفعيل المجدول الزمني بنجاح.")
    except Exception as e:
        print(f"⚠️ فشل بدء المجدول: {e}")

    # تشغيل البوت بنظام Polling للتجربة المحلية
    print("📡 البوت متصل الآن بنظام Polling... جرب أرسل /start")
    application.run_polling()
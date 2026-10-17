import os
from dotenv import load_dotenv

load_dotenv()

# TELEGRAM_BOT_TOKEN is loaded from environment variables (.env)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
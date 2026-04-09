# services/scheduler.py
import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram.ext import Application

from database.db_handler import db_handler
from bot.messages import get_daily_message, NIGHTLY_EVALUATION_PROMPT
from keyboards import get_nightly_evaluation_keyboard

logger = logging.getLogger(__name__)

class Scheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.bot_app = None # Will be set during start()

    def start(self, bot_app: Application):
        """
        Starts the scheduler and sets the bot application instance.
        """
        self.bot_app = bot_app
        self.add_jobs()
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Scheduler started.")
        else:
            logger.info("Scheduler already running.")

    def add_jobs(self):
        """
        Adds the cron jobs to the scheduler.
        """
        # Daily tasks job (7:00 AM)
        self.scheduler.add_job(
            self.send_daily_tasks,
            'cron',
            hour=7,
            minute=0,
            args=[self.bot_app],
            id='daily_tasks_job',
            replace_existing=True
        )
        logger.info("Added daily tasks job for 7:00 AM.")

        # Nightly evaluation job (12:00 AM)
        self.scheduler.add_job(
            self.send_nightly_evaluation,
            'cron',
            hour=0,
            minute=0,
            args=[self.bot_app],
            id='nightly_evaluation_job',
            replace_existing=True
        )
        logger.info("Added nightly evaluation job for 12:00 AM.")

    async def send_daily_tasks(self, bot_app: Application):
        """Sends daily tasks message to all active users."""
        active_users = db_handler.get_all_active_users()
        for user in active_users:
            user_id = user['user_id']
            track = user.get('track', 'path_sadad_medium')
            current_day = user.get('current_day', 1)
            
            message_text = get_daily_message(track_key=track, day_index=current_day - 1) # day_index is 0-based
            
            try:
                await bot_app.bot.send_message(
                    chat_id=user_id,
                    text=message_text,
                    parse_mode='MarkdownV2'
                )
                db_handler.update_user(user_id, last_daily_message_sent=datetime.now())
                logger.info(f"Sent daily tasks to user {user_id} for day {current_day}.")
            except Exception as e:
                logger.error(f"Failed to send daily tasks to user {user_id}: {e}")

    async def send_nightly_evaluation(self, bot_app: Application):
        """Sends nightly evaluation message to all active users."""
        active_users = db_handler.get_all_active_users()
        for user in active_users:
            user_id = user['user_id']
            
            try:
                await bot_app.bot.send_message(
                    chat_id=user_id,
                    text=NIGHTLY_EVALUATION_PROMPT,
                    reply_markup=get_nightly_evaluation_keyboard(),
                    parse_mode='MarkdownV2'
                )
                db_handler.update_user(user_id, last_nightly_evaluation_sent=datetime.now())
                # Increment day for the next day's tasks
                db_handler.increment_user_day(user_id)
                logger.info(f"Sent nightly evaluation to user {user_id}.")
            except Exception as e:
                logger.error(f"Failed to send nightly evaluation to user {user_id}: {e}")

scheduler_instance = Scheduler()
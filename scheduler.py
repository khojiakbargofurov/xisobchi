from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime
import logging

from database import get_all_users, get_user_language
from strings import get_str

async def send_daily_notification(bot):
    user_ids = get_all_users()
    for user_id in user_ids:
        try:
            lang = get_user_language(user_id) or "uz"
            await bot.send_message(user_id, get_str("daily_notification", lang), parse_mode="HTML")
        except Exception as e:
            logging.error(f"Failed to send notification to {user_id}: {e}")

def setup_scheduler(bot):
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        send_daily_notification, 
        'cron', 
        hour=8, 
        minute=0, 
        args=[bot]
    )
    scheduler.start()
    return scheduler

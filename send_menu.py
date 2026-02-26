import asyncio
from aiogram import Bot
import sqlite3
from main import get_main_menu
import os
from dotenv import load_dotenv

load_dotenv()
API_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=API_TOKEN)

async def main():
    conn = sqlite3.connect("finance_bot.db")
    c = conn.cursor()
    c.execute("SELECT user_id, language FROM users")
    users = c.fetchall()
    for u in users:
        user_id, lang = u[0], u[1]
        if not lang:
            lang = "uz"
        try:
            await bot.send_message(user_id, "Bosh menyu va Web App tugmalari yangilandi! 🔄\nEndi 'Dashboard' tugmasi aniq sizning ma'lumotlaringizni ochadi.", reply_markup=get_main_menu(user_id, lang))
        except Exception as e:
            print(f"Failed {user_id}: {e}")
    await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())

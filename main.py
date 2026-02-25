import asyncio
import logging
import os
import re
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram_sqlite_storage.sqlitestore import SQLStorage
from dotenv import load_dotenv
import logging.handlers

from database import (
    init_db, add_user, get_user_language, update_user_language,
    update_user_phone, update_user_name, add_transaction, get_balance,
    set_limit, clear_user_data
)
from processors import parse_transaction
from advice import generate_health_summary, generate_dashboard, get_saving_tips
from scheduler import setup_scheduler
from currency import convert_to_uzs
from strings import get_str

load_dotenv()

# Configure logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.handlers.RotatingFileHandler("bot_log.txt", maxBytes=5*1024*1024, backupCount=2)
    ]
)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
# BOT_TOKEN should be in .env
API_TOKEN = os.getenv("BOT_TOKEN")
if not API_TOKEN:
    logger.error("BOT_TOKEN not found in environment variables!")
    exit(1)

bot = Bot(token=API_TOKEN)
# Use SQLite for FSM storage to survive restarts
storage = SQLStorage("fsm_state.db")
dp = Dispatcher(storage=storage)

class Registration(StatesGroup):
    waiting_for_language = State()
    waiting_for_phone = State()
    waiting_for_name = State()

class FinanceManage(StatesGroup):
    waiting_for_limit = State()

def get_main_menu(lang="uz"):
    WEBAPP_URL = os.getenv("WEBAPP_URL", "https://your-domain.com") # User needs to replace this
    buttons = [
        [KeyboardButton(text=get_str("btn_dashboard", lang), web_app=types.WebAppInfo(url=WEBAPP_URL)), KeyboardButton(text=get_str("btn_balance", lang))],
        [KeyboardButton(text=get_str("btn_report", lang)), KeyboardButton(text=get_str("btn_limits", lang))],
        [KeyboardButton(text=get_str("btn_help", lang))]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

@dp.message(Command("start"))
async def send_welcome(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    clear_user_data(user_id) # Reset data as requested: "doim yangi kirganda hamma malumoti 0 bolsin"
    add_user(user_id)
    buttons = [
        [KeyboardButton(text=get_str("lang_uz_btn")), KeyboardButton(text=get_str("lang_ru_btn"))]
    ]
    keyboard = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)
    await message.answer(get_str("choose_language"), reply_markup=keyboard)
    await state.set_state(Registration.waiting_for_language)

@dp.message(Registration.waiting_for_language, F.text.in_([get_str("lang_uz_btn"), get_str("lang_ru_btn")]))
async def process_language_selection(message: types.Message, state: FSMContext):
    lang = "uz" if "🇺🇿" in message.text else "ru"
    update_user_language(message.from_user.id, lang)
    
    buttons = [
        [KeyboardButton(text=get_str("btn_send_phone", lang), request_contact=True)]
    ]
    keyboard = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)
    
    await message.answer(
        get_str("detailed_welcome", lang),
        reply_markup=keyboard,
        parse_mode="Markdown"
    )
    await state.set_state(Registration.waiting_for_phone)

@dp.message(Registration.waiting_for_phone, F.contact)
async def process_contact(message: types.Message, state: FSMContext):
    lang = get_user_language(message.from_user.id) or "uz"
    update_user_phone(message.from_user.id, message.contact.phone_number)
    await message.answer(get_str("ask_name", lang), reply_markup=ReplyKeyboardRemove())
    await state.set_state(Registration.waiting_for_name)

@dp.message(Registration.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    lang = get_user_language(message.from_user.id) or "uz"
    update_user_name(message.from_user.id, message.text)
    await message.answer(get_str("welcome_final", lang, name=message.text))
    await message.answer(get_str("main_menu", lang), reply_markup=get_main_menu(lang))
    await state.clear()

@dp.message(F.text.in_(["💰 Balans", "💰 Баланс"]))
async def show_balance(message: types.Message):
    lang = get_user_language(message.from_user.id) or "uz"
    balance = get_balance(message.from_user.id)
    await message.answer(f"💰 {get_str('balance', lang)}: **{balance:,.0f} so'm**", parse_mode="Markdown")

@dp.message(F.text.in_(["📈 Dashboard", "📈 Дашборд"]))
async def show_dashboard(message: types.Message):
    lang = get_user_language(message.from_user.id) or "uz"
    dashboard = generate_dashboard(message.from_user.id, lang)
    await message.answer(dashboard, parse_mode="Markdown")

@dp.message(F.text.in_(["📊 Hisobot", "📊 Отчет"]))
async def show_report(message: types.Message):
    lang = get_user_language(message.from_user.id) or "uz"
    report = generate_health_summary(message.from_user.id, lang)
    await message.answer(report, parse_mode="Markdown")


@dp.message(F.text.in_(["⚙️ Limitlar", "⚙️ Лимиты"]))
async def ask_limit(message: types.Message, state: FSMContext):
    lang = get_user_language(message.from_user.id) or "uz"
    msg = "Limit o'rnatish uchun kategoriya va summani yozing (masalan, 'bozor 1000000'):" if lang == "uz" else "Чтобы установить лимит, напишите категорию и сумму (например, 'рынок 1000000'):"
    await message.answer(msg)
    await state.set_state(FinanceManage.waiting_for_limit)

@dp.message(FinanceManage.waiting_for_limit)
async def process_limit(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    parts = message.text.split()
    if len(parts) >= 2:
        cat, limit_amt_str = parts[0], parts[1]
        try:
            limit_amt = float(re.sub(r'[^\d.]', '', limit_amt_str))
            set_limit(user_id, cat.lower(), limit_amt)
            await message.answer(f"✅ {cat.capitalize()} uchun oylik limit {limit_amt:,.0f} so'm qilib belgilandi.")
            await state.clear()
            return
        except: pass
    await message.answer("Xato! Masalan: 'bozor 1000000'" if get_user_language(user_id) == "uz" else "Ошибка! Например: 'рынок 1000000'")

@dp.message(F.text.in_(["❓ Yordam", "❓ Помощь"]))
async def show_help(message: types.Message):
    lang = get_user_language(message.from_user.id) or "uz"
    await message.answer(get_str("help_text", lang), parse_mode="Markdown")

@dp.errors()
async def error_handler(event: types.ErrorEvent):
    logger.exception(f"Update: {event.update}\nException: {event.exception}")
    try:
        if event.update.message:
            await event.update.message.answer("⚠️ Xatolik yuz berdi. Iltimos, keyinroq urinib ko'ring." if get_user_language(event.update.message.from_user.id) == "uz" else "⚠️ Произошла ошибка. Пожалуйста, попробуйте позже.")
    except:
        pass

@dp.message(F.text)
async def handle_transaction(message: types.Message):
    user_id = message.from_user.id
    lang = get_user_language(user_id) or "uz"
    
    amount, category, currency, trans_type = parse_transaction(message.text)
    
    if amount is None:
        return 
    
    # Conversion
    rate = 1.0
    amount_uzs = amount
    if currency != "UZS":
        amount_uzs, rate = convert_to_uzs(amount, currency)
    
    if trans_type == "income":
        add_transaction(user_id, 'income', amount_uzs, 'daromad', message.text)
        await message.answer(get_str("saved_income", lang, amount=amount_uzs))
    else:
        # It's an expense
        add_transaction(user_id, 'expense', amount_uzs, category, message.text)
        
        # Format response according to user template request
        resp = get_str("saved", lang, 
                       amount=amount, 
                       currency=currency, 
                       category_name=category.capitalize(),
                       description=message.text,
                       date=datetime.now().strftime("%d.%m.%Y"),
                       category_icon="📂")
        
        if currency != "UZS":
            resp += get_str("converted", lang, currency=currency, rate=rate)
            
        await message.answer(resp)

async def main():
    init_db()
    setup_scheduler(bot)
    logger.info("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped.")

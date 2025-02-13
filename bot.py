import os
import json
import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv
import re
import firebase_admin
from firebase_admin import credentials, firestore
from workout_data import Workout, days_of_week, base_weights, workout_data

# Настройка логирования
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Загрузка переменных окружения
load_dotenv()

# Константы
ADMIN_ID = os.getenv("ADMIN_ID", "5004718978")
ADMIN_USERNAME = "@Zelenskii_ivan"

def initialize_firebase():
    """Инициализирует Firebase."""
    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate('firebase_config.json')
            firebase_admin.initialize_app(cred)
            print("✅ Firebase инициализирован")
        return firestore.client()
    except Exception as e:
        print(f"❌ Ошибка инициализации Firebase: {str(e)}")
        raise

def initialize_bot():
    """Инициализирует Telegram-бота."""
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("Переменная окружения BOT_TOKEN не найдена.")
    return Bot(token=token)

# Основная инициализация
try:
    print("\n🚀 Начало инициализации...")
    db = initialize_firebase()
    bot = initialize_bot()
    dp = Dispatcher(storage=MemoryStorage())
    print("✅ Бот успешно инициализирован")
except Exception as e:
    print(f"❌ Критическая ошибка: {type(e).__name__}: {e}")
    logger.error(f"Ошибка инициализации: {e}")
    exit(1)

@dp.message(Command("start"))
async def start_command(message: types.Message):
    try:
        await message.reply(
            "Привет! Я твой фитнес-бот. Вот что я умею:\n"
            "/workout - Показать программу тренировок\n"
            "/add_exercise - Добавить упражнение\n"
            "/view_exercises - Посмотреть упражнения\n"
            "/delete_exercise - Удалить упражнение\n"
            "/help - Помощь"
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /start: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

@dp.message(Command("workout"))
async def workout_command(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        for day in days_of_week:
            builder.button(text=day, callback_data=f"day_{day}")
        builder.adjust(2)
        await message.reply("Выберите день тренировки:", reply_markup=builder.as_markup())
    except Exception as e:
        logger.error(f"Ошибка в команде /workout: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

@dp.callback_query(lambda c: c.data.startswith("day_"))
async def process_day_selection(callback_query: types.CallbackQuery):
    try:
        day = callback_query.data.split("_")[1]
        if day in workout_data:
            exercises = workout_data[day]
            response = f"🏋️‍♂️ Программа на {day}:\n\n"
            for exercise in exercises:
                response += (f"• {exercise.name}\n"
                           f"  Подходы: {exercise.sets}\n"
                           f"  Повторения: {exercise.reps}\n"
                           f"  Вес: {exercise.weight} кг\n\n")
            await callback_query.message.edit_text(response)
        else:
            await callback_query.answer("День не найден")
    except Exception as e:
        logger.error(f"Ошибка при выборе дня: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Добавьте остальные обработчики из предыдущей версии бота
# (add_exercise_command, view_exercises_command, delete_exercise_command и т.д.)

@dp.message(Command("help"))
async def help_command(message: types.Message):
    try:
        await message.reply(
            "Доступные команды:\n"
            "/workout - Показать программу тренировок\n"
            "/add_exercise - Добавить упражнение\n"
            "/view_exercises - Посмотреть упражнения\n"
            "/delete_exercise - Удалить упражнение\n"
            "/help - Помощь"
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /help: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

async def main():
    try:
        print("Бот запущен")
        await dp.start_polling(bot, skip_updates=True)
    except Exception as e:
        print(f"Критическая ошибка: {e}")
    finally:
        print("Закрываем сессию бота")
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())


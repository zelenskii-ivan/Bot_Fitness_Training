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
from aiogram.fsm.state import State, StatesGroup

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

# Добавим состояния для FSM
class ExerciseStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_sets = State()
    waiting_for_reps = State()
    waiting_for_weight = State()
    waiting_for_day = State()

# Добавим функции для работы с Firebase
async def save_user_data(user_id: int, data: dict):
    """Сохраняет данные пользователя в Firebase."""
    try:
        doc_ref = db.collection('users').document(str(user_id))
        doc_ref.set(data, merge=True)
        return True
    except Exception as e:
        logger.error(f"Ошибка сохранения данных пользователя: {e}")
        return False

async def get_user_data(user_id: int):
    """Получает данные пользователя из Firebase."""
    try:
        doc_ref = db.collection('users').document(str(user_id))
        doc = doc_ref.get()
        return doc.to_dict() if doc.exists else None
    except Exception as e:
        logger.error(f"Ошибка получения данных пользователя: {e}")
        return None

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
            "/register - Зарегистрироваться\n"
            "/add_exercise - Добавить упражнение (только для админа)\n"
            "/stats - Посмотреть статистику\n"
            "/feedback - Оставить отзыв\n"
            "/help - Помощь"
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /help: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик регистрации
@dp.message(Command("register"))
async def register_command(message: types.Message):
    try:
        user_id = message.from_user.id
        user_data = {
            'user_id': user_id,
            'username': message.from_user.username,
            'registered_at': firestore.SERVER_TIMESTAMP
        }
        if await save_user_data(user_id, user_data):
            await message.reply("✅ Регистрация успешна!")
        else:
            await message.reply("❌ Ошибка регистрации. Попробуйте позже.")
    except Exception as e:
        logger.error(f"Ошибка в команде /register: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик добавления упражнения
@dp.message(Command("add_exercise"))
async def add_exercise_command(message: types.Message, state: FSMContext):
    try:
        user_id = message.from_user.id
        if str(user_id) != ADMIN_ID:
            await message.reply("❌ Эта команда доступна только администратору.")
            return
        await state.set_state(ExerciseStates.waiting_for_name)
        await message.reply("Введите название упражнения:")
    except Exception as e:
        logger.error(f"Ошибка в команде /add_exercise: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчики состояний для добавления упражнения
@dp.message(ExerciseStates.waiting_for_name)
async def process_exercise_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(ExerciseStates.waiting_for_sets)
    await message.reply("Введите количество подходов:")

@dp.message(ExerciseStates.waiting_for_sets)
async def process_exercise_sets(message: types.Message, state: FSMContext):
    try:
        sets = int(message.text)
        await state.update_data(sets=sets)
        await state.set_state(ExerciseStates.waiting_for_reps)
        await message.reply("Введите количество повторений:")
    except ValueError:
        await message.reply("Пожалуйста, введите число.")

@dp.message(ExerciseStates.waiting_for_reps)
async def process_exercise_reps(message: types.Message, state: FSMContext):
    try:
        reps = int(message.text)
        await state.update_data(reps=reps)
        await state.set_state(ExerciseStates.waiting_for_weight)
        await message.reply("Введите вес (в кг):")
    except ValueError:
        await message.reply("Пожалуйста, введите число.")

@dp.message(ExerciseStates.waiting_for_weight)
async def process_exercise_weight(message: types.Message, state: FSMContext):
    try:
        weight = float(message.text)
        data = await state.get_data()
        exercise = Workout(
            name=data['name'],
            sets=data['sets'],
            reps=data['reps'],
            weight=weight,
            day="Понедельник"  # По умолчанию
        )
        # Сохраняем в Firebase
        doc_ref = db.collection('exercises').add(exercise.to_dict())
        await state.clear()
        await message.reply("✅ Упражнение успешно добавлено!")
    except ValueError:
        await message.reply("Пожалуйста, введите число.")
    except Exception as e:
        logger.error(f"Ошибка сохранения упражнения: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик просмотра статистики
@dp.message(Command("stats"))
async def stats_command(message: types.Message):
    try:
        user_id = message.from_user.id
        user_data = await get_user_data(user_id)
        if not user_data:
            await message.reply("❌ Вы не зарегистрированы. Используйте /register")
            return
            
        # Получаем статистику тренировок
        exercises = db.collection('exercises').where('user_id', '==', str(user_id)).stream()
        stats = "📊 Ваша статистика:\n\n"
        for exercise in exercises:
            data = exercise.to_dict()
            stats += f"• {data['name']}\n"
            stats += f"  Последний вес: {data.get('completed_weight', 'Нет данных')} кг\n"
            stats += f"  Последние повторения: {data.get('completed_reps', 'Нет данных')}\n\n"
            
        await message.reply(stats)
    except Exception as e:
        logger.error(f"Ошибка в команде /stats: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик обратной связи
@dp.message(Command("feedback"))
async def feedback_command(message: types.Message):
    try:
        # Отправляем сообщение администратору
        admin_message = f"💬 Новый отзыв от {message.from_user.username} (ID: {message.from_user.id}):\n\n{message.text}"
        await bot.send_message(ADMIN_ID, admin_message)
        await message.reply("✅ Спасибо за отзыв! Мы обязательно его рассмотрим.")
    except Exception as e:
        logger.error(f"Ошибка в команде /feedback: {e}", exc_info=True)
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


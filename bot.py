import os
import json
import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv
import re
import firebase_admin
from firebase_admin import credentials, firestore
from workout_data import Workout, days_of_week, base_weights, workout_data, male_workout_data, female_workout_data, male_days, female_days
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import io
import pandas as pd
from handlers import donations, goals, reminders, stats, admin

# Настройка логирования
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Загрузка переменных окружения
load_dotenv()

# Константы
ADMIN_ID = os.getenv("ADMIN_ID", "5004718978")
ADMIN_USERNAME = "@Zelenskii_ivan"

# Константы для донатов
DONATION_OPTIONS = {
    'small': {
        'amount': 100,
        'description': '☕ На кофе',
        'benefits': ['🎉 Особая благодарность']
    },
    'medium': {
        'amount': 300,
        'description': '🏋️‍♂️ Поддержка проекта',
        'benefits': [
            '🎉 Особая благодарность',
            '💫 Статус спонсора в профиле'
        ]
    },
    'large': {
        'amount': 500,
        'description': '🚀 Премиум поддержка',
        'benefits': [
            '🎉 Особая благодарность',
            '💫 Статус спонсора в профиле',
            '👑 Эксклюзивные достижения',
            '🎯 Расширенная статистика'
        ]
    },
    'custom': {
        'description': '💎 Своя сумма',
        'benefits': [
            '🎉 Особая благодарность',
            '💫 Статус спонсора в профиле',
            '👑 Эксклюзивные достижения',
            '🎯 Расширенная статистика',
            '🌟 Индивидуальные консультации'
        ]
    }
}

# Достижения
ACHIEVEMENTS = {
    'first_workout': {
        'name': '🎯 Первая тренировка',
        'description': 'Выполните свою первую тренировку',
        'points': 10
    },
    'workout_streak': {
        'name': '🔥 Серия тренировок',
        'description': 'Тренируйтесь 5 дней подряд',
        'points': 50
    },
    'weight_milestone': {
        'name': '💪 Силовой рубеж',
        'description': 'Достигните нового рекорда в упражнении',
        'points': 30
    },
    'volume_master': {
        'name': '📊 Мастер объема',
        'description': 'Достигните общего объема 1000кг за тренировку',
        'points': 40
    },
    'feedback_active': {
        'name': '💬 Активный пользователь',
        'description': 'Оставьте 5 отзывов или предложений',
        'points': 20
    }
}

# Состояния FSM
class ExerciseStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_sets = State()
    waiting_for_reps = State()
    waiting_for_weight = State()
    waiting_for_day = State()

class EditWorkoutStates(StatesGroup):
    waiting_for_exercise = State()
    waiting_for_parameter = State()
    waiting_for_value = State()

class FeedbackStates(StatesGroup):
    waiting_for_type = State()
    waiting_for_message = State()

class GoalStates(StatesGroup):
    waiting_for_type = State()
    waiting_for_target = State()
    waiting_for_deadline = State()

class ReminderStates(StatesGroup):
    waiting_for_time = State()
    waiting_for_days = State()

# Глобальные переменные
db = None
dp = None
bot = None
workout_data = None
current_program = {}  # Для хранения текущей программы пользователя

# Создаем диспетчер сразу
dp = Dispatcher(storage=MemoryStorage())

# Инициализация Firebase
def initialize_firebase():
    try:
        import json
        import os
        from firebase_admin import credentials, initialize_app, firestore
        
        firebase_config = os.getenv('FIREBASE_CONFIG')
        if not firebase_config:
            print("❌ FIREBASE_CONFIG не найден в переменных окружения")
            return None
            
        try:
            # Попытка загрузить JSON
            config_dict = json.loads(firebase_config)
            
            # Проверяем наличие всех необходимых полей
            required_fields = ['type', 'project_id', 'private_key', 'client_email']
            for field in required_fields:
                if field not in config_dict:
                    print(f"❌ Отсутствует обязательное поле: {field}")
                    return None
                    
            # Исправляем формат private_key если нужно
            if '\\n' in config_dict['private_key']:
                config_dict['private_key'] = config_dict['private_key'].replace('\\n', '\n')
                
            cred = credentials.Certificate(config_dict)
            firebase_admin.initialize_app(cred)
            db = firestore.client()
            print("✅ Firebase успешно инициализирован")
            return db
            
        except json.JSONDecodeError as e:
            print(f"❌ Ошибка парсинга JSON: {e}")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка инициализации Firebase: {e}")
        return None

# Инициализация бота
async def initialize_bot():
    try:
        token = os.getenv('BOT_TOKEN')
        if not token:
            raise ValueError("BOT_TOKEN не найден в переменных окружения")
            
        print(f"🔑 Токен получен (первые 5 символов: {token[:5]}...)")
        bot = Bot(token=token)
        
        # Проверяем валидность токена
        try:
            bot_info = await bot.get_me()
            print(f"✅ Бот успешно инициализирован: @{bot_info.username}")
            return bot
        except Exception as e:
            print(f"❌ Ошибка проверки токена: {e}")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка инициализации бота: {e}")
        return None

# Создание основной клавиатуры
def get_main_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="🏋️‍♂️ Программа тренировок")
    builder.button(text="➕ Добавить упражнение")
    builder.button(text="📋 Мои упражнения")
    builder.button(text="❌ Удалить упражнение")
    builder.button(text="📊 Статистика")
    builder.button(text="🎯 Мои цели")
    builder.button(text="📅 Календарь")
    builder.button(text="⏰ Напоминания")
    builder.button(text="🏆 Достижения")
    builder.button(text="💖 Поддержать")
    builder.button(text="💬 Обратная связь")
    builder.button(text="ℹ️ Помощь")
    builder.adjust(2, 2, 2, 2, 2, 2)
    return builder.as_markup(
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )

# Основная инициализация
async def main():
    try:
        global db, bot, workout_data
        print("\n🚀 Начало инициализации...")
        db = initialize_firebase()
        bot = await initialize_bot()
        workout_data = {day: [] for day in days_of_week}
        print("✅ Бот успешно инициализирован")
        
        # Запускаем поллинг
        await dp.start_polling(bot)
    except Exception as e:
        print(f"❌ Критическая ошибка: {type(e).__name__}: {e}")
        logger.error(f"Ошибка инициализации: {e}")
        exit(1)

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

async def save_workout_history(user_id: str, exercise_data: dict):
    """Сохраняет историю тренировки."""
    try:
        db.collection('workout_history').add({
            'user_id': user_id,
            'exercise_name': exercise_data['name'],
            'weight': exercise_data['weight'],
            'reps': exercise_data['reps'],
            'sets': exercise_data['sets'],
            'date': datetime.now(),
            'volume': exercise_data['weight'] * exercise_data['reps'] * exercise_data['sets']
        })
        return True
    except Exception as e:
        logger.error(f"Ошибка сохранения истории: {e}")
        return False

# Функция создания графика прогресса
async def create_progress_graph(user_id: str, exercise_name: str = None) -> io.BytesIO:
    try:
        query = db.collection('workout_history').where('user_id', '==', user_id)
        if exercise_name:
            query = query.where('exercise_name', '==', exercise_name)
        
        start_date = datetime.now() - timedelta(days=30)
        history = query.where('date', '>=', start_date).order_by('date').stream()
        
        dates = []
        weights = []
        volumes = []
        
        for record in history:
            data = record.to_dict()
            dates.append(data['date'])
            weights.append(data['weight'])
            volumes.append(data['volume'])
        
        plt.figure(figsize=(12, 6))
        
        # График весов и объемов
        plt.subplot(2, 1, 1)
        plt.plot(dates, weights, 'b-', label='Рабочий вес (кг)')
        plt.title(f'Прогресс: {exercise_name if exercise_name else "Общий"}')
        plt.legend()
        plt.grid(True)
        
        plt.subplot(2, 1, 2)
        plt.plot(dates, volumes, 'r-', label='Общий объем (кг)')
        plt.legend()
        plt.grid(True)
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        plt.close()
        
        return buf
        
    except Exception as e:
        logger.error(f"Ошибка создания графика: {e}")
        return None

# Обработчики команд
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    try:
        # Создаем клавиатуру
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🏋️‍♂️ Тренировки")],
                [KeyboardButton(text="📅 Календарь")],
                [KeyboardButton(text="💖 Поддержать")]
            ],
            resize_keyboard=True
        )
        
        # Отправляем приветственное сообщение
        await message.answer(
            "👋 Привет! Я бот для отслеживания тренировок.\n\n"
            "Выберите действие:",
            reply_markup=keyboard
        )
        print(f"✅ Команда /start выполнена для пользователя {message.from_user.id}")
        
    except Exception as e:
        print(f"❌ Ошибка в команде /start: {e}")
        logger.error(f"Ошибка в команде /start: {e}")

@dp.message(Command("workout"))
async def workout_command(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        for day in days_of_week:
            builder.button(text=f"📅 {day}", callback_data=f"day_{day}")
        builder.adjust(2)
        await message.reply(
            "📅 Выберите день тренировки:",
            reply_markup=builder.as_markup()
        )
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
                response += (
                    f"• {exercise.name}\n"
                    f"  Подходы: {exercise.sets} x {exercise.reps}\n"
                    f"  Рабочий вес: {exercise.weight} кг\n\n"
                )
            
            # Добавляем кнопки действий
            builder = InlineKeyboardBuilder()
            builder.button(text="✏️ Редактировать", callback_data=f"edit_day_{day}")
            builder.button(text="📊 Статистика", callback_data=f"stats_day_{day}")
            builder.adjust(2)
            
            await callback_query.message.edit_text(
                response,
                reply_markup=builder.as_markup()
            )
        else:
            await callback_query.answer("День не найден")
    except Exception as e:
        logger.error(f"Ошибка при выборе дня: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Обработчики текстовых команд
@dp.message(lambda message: message.text == "🏋️‍♂️ Программа тренировок")
async def show_program_choice(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="👨 Мужская программа", callback_data="program_male")
    builder.button(text="👩 Женская программа", callback_data="program_female")
    builder.adjust(1)
    
    await message.reply(
        "Выберите программу тренировок:",
        reply_markup=builder.as_markup()
    )

@dp.callback_query(lambda c: c.data.startswith("program_"))
async def process_program_choice(callback: types.CallbackQuery):
    program_type = callback.data.split("_")[1]
    user_id = str(callback.from_user.id)
    
    # Сохраняем выбор программы
    current_program[user_id] = program_type
    
    # Выбираем соответствующие данные
    days = male_days if program_type == "male" else female_days
    
    builder = InlineKeyboardBuilder()
    for day in days:
        builder.button(text=day, callback_data=f"day_{day}")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "Выберите день тренировки:",
        reply_markup=builder.as_markup()
    )

@dp.callback_query(lambda c: c.data.startswith("day_"))
async def show_day_exercises(callback: types.CallbackQuery):
    try:
        user_id = str(callback.from_user.id)
        day_name = callback.data.split("_")[1]
        
        # Определяем текущую программу пользователя
        program = male_workout_data if current_program.get(user_id) == "male" else female_workout_data
        
        if day_name in program:
            exercises = program[day_name]
            message_text = f"🗓 {day_name}:\n\n"
            
            for i, exercise in enumerate(exercises, 1):
                message_text += (
                    f"{i}. {exercise.name}\n"
                    f"   Подходы: {exercise.sets}\n"
                    f"   Повторения: {exercise.reps}\n"
                    f"   Вес: {exercise.weight} кг\n\n"
                )
                
            builder = InlineKeyboardBuilder()
            for i, exercise in enumerate(exercises, 1):
                builder.button(
                    text=f"✏️ {exercise.name}", 
                    callback_data=f"edit_{day_name}_{i-1}"
                )
            builder.adjust(1)
            
            await callback.message.edit_text(
                message_text,
                reply_markup=builder.as_markup()
            )
    except Exception as e:
        logger.error(f"Ошибка при показе упражнений: {e}")
        await callback.answer("Произошла ошибка. Попробуйте позже.")

@dp.callback_query(lambda c: c.data.startswith("edit_"))
async def edit_exercise(callback: types.CallbackQuery):
    try:
        user_id = str(callback.from_user.id)
        _, day_name, exercise_idx = callback.data.split("_")
        exercise_idx = int(exercise_idx)
        
        # Определяем текущую программу пользователя
        program = male_workout_data if current_program.get(user_id) == "male" else female_workout_data
        
        if day_name in program:
            exercise = program[day_name][exercise_idx]
            
            builder = InlineKeyboardBuilder()
            builder.button(text="Вес", callback_data=f"change_weight_{day_name}_{exercise_idx}")
            builder.button(text="Повторения", callback_data=f"change_reps_{day_name}_{exercise_idx}")
            builder.adjust(2)
            
            await callback.message.edit_text(
                f"📝 Редактирование упражнения: {exercise.name}\n"
                f"Текущий вес: {exercise.weight} кг\n"
                f"Текущие повторения: {exercise.reps}\n\n"
                "Что хотите изменить?",
                reply_markup=builder.as_markup()
            )
    except Exception as e:
        logger.error(f"Ошибка при редактировании: {e}")
        await callback.answer("Произошла ошибка. Попробуйте позже.")

@dp.message(lambda message: message.text == "📋 Мои упражнения")
async def view_exercises(message: types.Message):
    await view_exercises_command(message)

@dp.message(lambda message: message.text == "❌ Удалить упражнение")
async def delete_exercise(message: types.Message):
    await delete_exercise_command(message)

@dp.message(lambda message: message.text == "📊 Статистика")
async def show_stats(message: types.Message):
    await stats_command(message)

@dp.message(lambda message: message.text == "📝 Редактировать программу")
async def edit_workout(message: types.Message):
    await edit_workout_command(message)

@dp.message(lambda message: message.text == "💬 Обратная связь")
async def show_feedback(message: types.Message):
    await feedback_command(message)

@dp.message(lambda message: message.text == "ℹ️ Помощь")
async def show_help(message: types.Message):
    await help_command(message)

@dp.message(Command("help"))
async def help_command(message: types.Message):
    try:
        help_text = (
            "🤖 Доступные команды:\n\n"
            "🏋️‍♂️ Тренировки:\n"
            "/workout - Показать программу тренировок\n"
            "/stats - Статистика и прогресс\n\n"
            "📝 Управление:\n"
            "/goals - Управление целями\n"
            "/calendar - Календарь тренировок\n"
            "/reminders - Настройка напоминаний\n\n"
            "🏆 Достижения:\n"
            "/achievements - Ваши достижения\n"
            "/leaderboard - Таблица лидеров\n\n"
            "💬 Обратная связь:\n"
            "/feedback - Оставить отзыв\n"
            "/donate - Поддержать проект\n\n"
            "ℹ️ Информация:\n"
            "/help - Показать это сообщение\n\n"
            f"По всем вопросам: {ADMIN_USERNAME}"
        )
        
        await message.reply(help_text, reply_markup=get_main_keyboard())
        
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
        doc_ref = db.collection('exercises').add(exercise.to_data())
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

# Обработчики обратной связи
@dp.message(Command("feedback"))
async def feedback_command(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Оставить отзыв", callback_data="feedback_review")
        builder.button(text="💡 Предложить идею", callback_data="feedback_suggestion")
        builder.button(text="🐛 Сообщить о проблеме", callback_data="feedback_bug")
        builder.button(text="❓ Задать вопрос", callback_data="feedback_question")
        builder.adjust(1)
        
        await message.reply(
            "📬 Выберите тип обратной связи:",
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в команде /feedback: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

@dp.callback_query(lambda c: c.data.startswith("feedback_"))
async def process_feedback_type(callback_query: types.CallbackQuery, state: FSMContext):
    try:
        feedback_type = callback_query.data.split("_")[1]
        
        await state.update_data(feedback_type=feedback_type)
        await state.set_state(FeedbackStates.waiting_for_message)
        
        messages = {
            "review": "📝 Напишите ваш отзыв о боте:",
            "suggestion": "💡 Опишите вашу идею или пожелание:",
            "bug": "🐛 Опишите проблему, с которой вы столкнулись:",
            "question": "❓ Задайте ваш вопрос:"
        }
        
        builder = InlineKeyboardBuilder()
        builder.button(text="❌ Отменить", callback_data="cancel_feedback")
        
        await callback_query.message.edit_text(
            messages[feedback_type],
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        logger.error(f"Ошибка при выборе типа обратной связи: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

@dp.message(FeedbackStates.waiting_for_message)
async def process_feedback_message(message: types.Message, state: FSMContext):
    try:
        data = await state.get_data()
        feedback_type = data['feedback_type']
        
        # Сохраняем обратную связь в Firebase
        feedback_data = {
            'user_id': str(message.from_user.id),
            'username': message.from_user.username,
            'type': feedback_type,
            'message': message.text,
            'date': datetime.now(),
            'status': 'new'
        }
        
        db.collection('feedback').add(feedback_data)
        
        # Отправляем уведомление администратору
        type_emoji = {
            'review': '📝',
            'suggestion': '💡',
            'bug': '🐛',
            'question': '❓'
        }
        
        admin_message = (
            f"{type_emoji[feedback_type]} Новая обратная связь!\n\n"
            f"👤 От: @{message.from_user.username} (ID: {message.from_user.id})\n"
            f"📝 Тип: {feedback_type}\n"
            f"📅 Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
            f"💬 Сообщение:\n{message.text}"
        )
        
        builder = InlineKeyboardBuilder()
        builder.button(
            text="✏️ Ответить",
            callback_data=f"reply_feedback_{message.from_user.id}"
        )
        builder.button(
            text="✅ Решено",
            callback_data=f"resolve_feedback_{message.from_user.id}"
        )
        builder.adjust(1)
        
        await bot.send_message(
            ADMIN_ID,
            admin_message,
            reply_markup=builder.as_markup()
        )
        
        await message.reply(
            "✅ Спасибо за вашу обратную связь!\n"
            "Мы обязательно рассмотрим ваше сообщение."
        )
        
        await state.clear()
        
    except Exception as e:
        logger.error(f"Ошибка при обработке обратной связи: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Добавляем обработчик просмотра упражнений
@dp.message(Command("view_exercises"))
async def view_exercises_command(message: types.Message):
    try:
        user_id = message.from_user.id
        user_data = await get_user_data(user_id)
        if not user_data:
            await message.reply("❌ Вы не зарегистрированы. Используйте /register")
            return
            
        # Получаем упражнения пользователя
        exercises = db.collection('exercises').where('user_id', '==', str(user_id)).stream()
        
        # Создаем клавиатуру с упражнениями
        builder = InlineKeyboardBuilder()
        exercises_list = []
        
        for exercise in exercises:
            data = exercise.to_dict()
            exercises_list.append(data)
            builder.button(
                text=f"🏋️‍♂️ {data['name']}",
                callback_data=f"exercise_{exercise.id}"
            )
        
        if not exercises_list:
            await message.reply("У вас пока нет добавленных упражнений.")
            return
            
        builder.adjust(1)  # По одной кнопке в строке
        
        await message.reply(
            "📋 Ваши упражнения:\n"
            "Нажмите на упражнение для подробной информации:",
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в команде /view_exercises: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Добавляем обработчик нажатия на упражнение
@dp.callback_query(lambda c: c.data.startswith("exercise_"))
async def process_exercise_selection(callback_query: types.CallbackQuery):
    try:
        exercise_id = callback_query.data.split("_")[1]
        exercise_doc = db.collection('exercises').document(exercise_id).get()
        
        if not exercise_doc.exists:
            await callback_query.answer("Упражнение не найдено")
            return
            
        data = exercise_doc.to_dict()
        response = (
            f"🏋️‍♂️ {data['name']}\n\n"
            f"Подходы: {data['sets']}\n"
            f"Повторения: {data['reps']}\n"
            f"Вес: {data['weight']} кг\n"
            f"День: {data['day']}\n\n"
            f"Последний результат:\n"
            f"Вес: {data.get('completed_weight', 'Нет данных')} кг\n"
            f"Повторения: {data.get('completed_reps', 'Нет данных')}"
        )
        
        # Создаем кнопки действий
        builder = InlineKeyboardBuilder()
        builder.button(text="✏️ Редактировать", callback_data=f"edit_{exercise_id}")
        builder.button(text="❌ Удалить", callback_data=f"delete_{exercise_id}")
        builder.button(text="📊 Статистика", callback_data=f"stats_{exercise_id}")
        builder.adjust(2)
        
        await callback_query.message.edit_text(
            response,
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        logger.error(f"Ошибка при выборе упражнения: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Добавляем обработчик удаления упражнений
@dp.message(Command("delete_exercise"))
async def delete_exercise_command(message: types.Message):
    try:
        user_id = message.from_user.id
        user_data = await get_user_data(user_id)
        if not user_data:
            await message.reply("❌ Вы не зарегистрированы. Используйте /register")
            return
            
        # Получаем упражнения пользователя
        exercises = db.collection('exercises').where('user_id', '==', str(user_id)).stream()
        
        # Создаем клавиатуру с упражнениями для удаления
        builder = InlineKeyboardBuilder()
        exercises_list = []
        
        for exercise in exercises:
            data = exercise.to_dict()
            exercises_list.append(data)
            builder.button(
                text=f"❌ {data['name']}",
                callback_data=f"delete_{exercise.id}"
            )
        
        if not exercises_list:
            await message.reply("У вас пока нет упражнений для удаления.")
            return
            
        builder.adjust(1)  # По одной кнопке в строке
        
        await message.reply(
            "❌ Выберите упражнение для удаления:\n"
            "⚠️ Внимание: это действие нельзя отменить!",
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в команде /delete_exercise: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Добавляем обработчик подтверждения удаления
@dp.callback_query(lambda c: c.data.startswith("delete_"))
async def process_delete_exercise(callback_query: types.CallbackQuery):
    try:
        exercise_id = callback_query.data.split("_")[1]
        
        # Создаем кнопки подтверждения
        builder = InlineKeyboardBuilder()
        builder.button(
            text="✅ Да, удалить",
            callback_data=f"confirm_delete_{exercise_id}"
        )
        builder.button(
            text="❌ Отмена",
            callback_data="cancel_delete"
        )
        builder.adjust(2)
        
        await callback_query.message.edit_text(
            "⚠️ Вы уверены, что хотите удалить это упражнение?",
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        logger.error(f"Ошибка при подтверждении удаления: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Добавляем обработчик окончательного удаления
@dp.callback_query(lambda c: c.data.startswith("confirm_delete_"))
async def process_confirm_delete(callback_query: types.CallbackQuery):
    try:
        exercise_id = callback_query.data.split("_")[2]
        
        # Удаляем упражнение из Firebase
        db.collection('exercises').document(exercise_id).delete()
        
        await callback_query.message.edit_text(
            "✅ Упражнение успешно удалено!"
        )
        
    except Exception as e:
        logger.error(f"Ошибка при удалении: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Добавляем обработчик отмены удаления
@dp.callback_query(lambda c: c.data == "cancel_delete")
async def process_cancel_delete(callback_query: types.CallbackQuery):
    try:
        await callback_query.message.edit_text(
            "❌ Удаление отменено."
        )
    except Exception as e:
        logger.error(f"Ошибка при отмене удаления: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Обработчик текстовых сообщений (для кнопок клавиатуры)
@dp.message(lambda message: message.text in [
    "🏋️‍♂️ Программа тренировок",
    "📊 Статистика",
    "📝 Редактировать программу",
    "💬 Обратная связь",
    "ℹ️ Помощь"
])
async def process_keyboard_buttons(message: types.Message):
    try:
        commands = {
            "🏋️‍♂️ Программа тренировок": workout_command,
            "📊 Статистика": stats_command,
            "📝 Редактировать программу": edit_workout_command,
            "💬 Обратная связь": feedback_command,
            "ℹ️ Помощь": help_command
        }
        
        await commands[message.text](message)
        
    except Exception as e:
        logger.error(f"Ошибка при обработке кнопки: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

async def edit_workout_command(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        for day in days_of_week:
            builder.button(text=f"📅 {day}", callback_data=f"edit_day_{day}")
        builder.adjust(2)
        await message.reply(
            "📅 Выберите день для редактирования:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка в команде edit_workout: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчики целей
@dp.message(Command("goals"))
async def goals_command(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="🎯 Поставить цель", callback_data="set_goal")
        builder.button(text="📊 Мои цели", callback_data="view_goals")
        builder.button(text="✅ Достигнутые цели", callback_data="completed_goals")
        builder.adjust(1)
        
        await message.reply(
            "🎯 Управление целями:\n\n"
            "• Ставьте конкретные цели\n"
            "• Отслеживайте прогресс\n"
            "• Получайте награды за достижения",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /goals: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

@dp.callback_query(lambda c: c.data == "set_goal")
async def process_set_goal(callback_query: types.CallbackQuery, state: FSMContext):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="💪 Вес в упражнении", callback_data="goal_exercise_weight")
        builder.button(text="⚖️ Вес тела", callback_data="goal_body_weight")
        builder.button(text="🏋️‍♂️ Объем тренировок", callback_data="goal_volume")
        builder.adjust(1)
        
        await state.set_state(GoalStates.waiting_for_type)
        await callback_query.message.edit_text(
            "🎯 Выберите тип цели:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка при выборе типа цели: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Календарь тренировок
@dp.message(Command("calendar"))
async def calendar_command(message: types.Message):
    try:
        user_id = str(message.from_user.id)
        today = datetime.now()
        
        # Получаем тренировки на неделю
        start_week = today - timedelta(days=today.weekday())
        end_week = start_week + timedelta(days=6)
        
        calendar_text = "📅 Календарь тренировок:\n\n"
        
        for i in range(7):
            current_date = start_week + timedelta(days=i)
            day_name = days_of_week[current_date.weekday()]
            
            if day_name in workout_data:
                exercises = workout_data[day_name]
                exercise_names = [ex.name for ex in exercises]
                status = "✅" if current_date.date() < today.date() else "⏳"
            else:
                exercise_names = ["Отдых"]
                status = "💤"
                
            calendar_text += f"{status} {day_name}: {', '.join(exercise_names)}\n"
        
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Запланировать", callback_data="schedule_workout")
        builder.button(text="🔄 Обновить", callback_data="refresh_calendar")
        builder.adjust(2)
        
        await message.reply(
            calendar_text,
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        logger.error(f"Ошибка в команде /calendar: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик напоминаний
@dp.message(Command("reminders"))
async def reminders_command(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="⏰ Установить напоминание", callback_data="set_reminder")
        builder.button(text="📝 Мои напоминания", callback_data="view_reminders")
        builder.button(text="❌ Удалить напоминания", callback_data="delete_reminders")
        builder.adjust(1)
        
        await message.reply(
            "⏰ Управление напоминаниями:\n\n"
            "• Установите время тренировок\n"
            "• Получайте уведомления\n"
            "• Не пропускайте занятия",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /reminders: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

@dp.callback_query(lambda c: c.data == "set_reminder")
async def process_set_reminder(callback_query: types.CallbackQuery, state: FSMContext):
    try:
        builder = InlineKeyboardBuilder()
        # Добавляем популярные времена для тренировок
        times = ["07:00", "09:00", "12:00", "15:00", "18:00", "20:00"]
        for time in times:
            builder.button(text=f"⏰ {time}", callback_data=f"reminder_time_{time}")
        builder.button(text="🕐 Другое время", callback_data="custom_time")
        builder.adjust(2)
        
        await state.set_state(ReminderStates.waiting_for_time)
        await callback_query.message.edit_text(
            "⏰ Выберите время для напоминаний:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка при установке напоминания: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Функции для работы с напоминаниями
async def save_reminder(user_id: str, reminder_data: dict):
    try:
        reminder_data['created_at'] = datetime.now()
        reminder_data['status'] = 'active'
        db.collection('reminders').add({
            'user_id': user_id,
            **reminder_data
        })
        return True
    except Exception as e:
        logger.error(f"Ошибка сохранения напоминания: {e}")
        return False

async def get_user_reminders(user_id: str):
    try:
        reminders = db.collection('reminders')\
            .where('user_id', '==', user_id)\
            .where('status', '==', 'active')\
            .stream()
        return [reminder.to_dict() for reminder in reminders]
    except Exception as e:
        logger.error(f"Ошибка получения напоминаний: {e}")
        return []

# Обработка платежей и запуск бота
@dp.callback_query(lambda c: c.data.startswith("paid_"))
async def process_payment_confirmation(callback_query: types.CallbackQuery):
    try:
        option_id = callback_query.data.split("_")[1]
        user_id = str(callback_query.from_user.id)
        username = callback_query.from_user.username
        
        # Сохраняем информацию о платеже
        payment_data = {
            'user_id': user_id,
            'username': username,
            'option': option_id,
            'amount': DONATION_OPTIONS[option_id]['amount'],
            'status': 'pending',
            'date': datetime.now()
        }
        
        db.collection('donations').add(payment_data)
        
        # Уведомляем администратора
        admin_text = (
            f"💰 Новый донат!\n\n"
            f"От: @{username}\n"
            f"Сумма: {payment_data['amount']}₽\n"
            f"Тип: {DONATION_OPTIONS[option_id]['description']}"
        )
        
        builder = InlineKeyboardBuilder()
        builder.button(
            text="✅ Подтвердить",
            callback_data=f"confirm_payment_{user_id}_{option_id}"
        )
        builder.button(
            text="❌ Отклонить",
            callback_data=f"reject_payment_{user_id}_{option_id}"
        )
        builder.adjust(2)
        
        await bot.send_message(
            ADMIN_ID,
            admin_text,
            reply_markup=builder.as_markup()
        )
        
        # Отвечаем пользователю
        await callback_query.message.edit_text(
            "✅ Спасибо за поддержку!\n\n"
            "Администратор проверит платеж и активирует все преимущества.\n"
            "Вы получите уведомление, когда это произойдет! 🎉"
        )
        
    except Exception as e:
        logger.error(f"Ошибка при подтверждении оплаты: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

@dp.message(lambda message: message.text == "💖 Поддержать")
async def show_donate(message: types.Message):
    try:
        donate_text = (
            "💖 Поддержать проект\n\n"
            "Если вам нравится бот, вы можете поддержать его развитие:\n\n"
            "💳 Карта: 2200 7013 8628 2732\n"
            "💰 СБП: +7 (989) 289-47-77\n\n"
            "Спасибо за вашу поддержку! 🙏"
        )
        
        builder = InlineKeyboardBuilder()
        builder.button(text="💳 Оплатить картой", callback_data="donate_card")
        builder.button(text="💰 Оплатить по СБП", callback_data="donate_sbp")
        builder.adjust(1)
        
        await message.reply(
            donate_text,
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка в команде поддержки: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Добавьте здесь новые обработчики
@dp.callback_query(lambda c: c.data == "donate_card")
async def process_card_donation(callback_query: types.CallbackQuery):
    await callback_query.answer("💳 Переход к оплате картой...")
    # Здесь можно добавить интеграцию с платежной системой

@dp.callback_query(lambda c: c.data == "donate_sbp")
async def process_sbp_donation(callback_query: types.CallbackQuery):
    await callback_query.answer("💰 Переход к оплате через СБП...")
    # Здесь можно добавить интеграцию с СБП

if __name__ == "__main__":
    asyncio.run(main())


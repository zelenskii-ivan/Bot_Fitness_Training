import os
import json
import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from dotenv import load_dotenv
import re
import firebase_admin
from firebase_admin import credentials, firestore
from workout_data import Workout, days_of_week, base_weights, workout_data
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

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

# Создаем клавиатуру с основными командами
def get_main_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="🏋️‍♂️ Программа тренировок")
    builder.button(text="➕ Добавить упражнение")
    builder.button(text="📋 Мои упражнения")
    builder.button(text="❌ Удалить упражнение")
    builder.button(text="📊 Статистика")
    builder.button(text="💬 Обратная связь")
    builder.button(text="ℹ️ Помощь")
    builder.adjust(2, 2, 2, 1)  # Расположение кнопок в строках
    return builder.as_markup(
        resize_keyboard=True,  # Размер кнопок подстраивается под текст
        input_field_placeholder="Выберите действие..."  # Подсказка в поле ввода
    )

@dp.message(Command("start"))
async def start_command(message: types.Message):
    try:
        await message.reply(
            "👋 Привет! Я твой фитнес-бот.\n"
            "Выберите действие на клавиатуре ниже:",
            reply_markup=get_main_keyboard()
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /start: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчики текстовых команд
@dp.message(lambda message: message.text == "🏋️‍♂️ Программа тренировок")
async def show_workout(message: types.Message):
    await workout_command(message)

@dp.message(lambda message: message.text == "➕ Добавить упражнение")
async def add_exercise(message: types.Message, state: FSMContext):
    await add_exercise_command(message, state)

@dp.message(lambda message: message.text == "📋 Мои упражнения")
async def view_exercises(message: types.Message):
    await view_exercises_command(message)

@dp.message(lambda message: message.text == "❌ Удалить упражнение")
async def delete_exercise(message: types.Message):
    await delete_exercise_command(message)

@dp.message(lambda message: message.text == "📊 Статистика")
async def show_stats(message: types.Message):
    await stats_command(message)

@dp.message(lambda message: message.text == "💬 Обратная связь")
async def show_feedback(message: types.Message):
    await feedback_command(message)

@dp.message(lambda message: message.text == "ℹ️ Помощь")
async def show_help(message: types.Message):
    await help_command(message)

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
            "📱 Доступные команды:\n\n"
            "🏋️‍♂️ Программа тренировок - Показать тренировки\n"
            "➕ Добавить упражнение - Добавить новое упражнение\n"
            "📋 Мои упражнения - Посмотреть ваши упражнения\n"
            "❌ Удалить упражнение - Удалить упражнение\n"
            "📊 Статистика - Ваша статистика\n"
            "💬 Обратная связь - Оставить отзыв\n"
            "ℹ️ Помощь - Показать это сообщение",
            reply_markup=get_main_keyboard()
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


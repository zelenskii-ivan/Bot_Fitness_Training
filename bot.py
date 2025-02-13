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
from bot_class import BotClass


# Настройка логирования
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Загрузка переменных окружения
load_dotenv()

# Константы
ADMIN_ID = os.getenv("ADMIN_ID", "5004718978")  # Ваш ID как значение по умолчанию
ADMIN_USERNAME = "@Zelenskii_ivan"  # Ваш username

# Функция проверки админа
def is_admin(user_id: int) -> bool:
    """Проверяет, является ли пользователь администратором."""
    return str(user_id) == ADMIN_ID

def format_private_key(key_str):
    """Форматирует private key в правильный PEM формат."""
    key_content = key_str.replace('-----BEGIN PRIVATE KEY-----', '')\
                        .replace('-----END PRIVATE KEY-----', '')\
                        .replace('\\n', '')\
                        .replace('\n', '')
    chunks = [key_content[i:i+64] for i in range(0, len(key_content), 64)]
    formatted_key = '-----BEGIN PRIVATE KEY-----\n' + \
                   '\n'.join(chunks) + \
                   '\n-----END PRIVATE KEY-----\n'
    return formatted_key

def load_firebase_config():
    """Загружает конфигурацию Firebase из файла."""
    try:
        file_path = os.path.abspath('firebase_config.json')
        print(f"📁 Путь к файлу: {file_path}")
        
        if not os.path.exists(file_path):
            print("❌ Файл не найден")
            return None
            
        with open(file_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            
        config_str = json.dumps(config, separators=(',', ':'))
        config = json.loads(config_str)
        print("✅ JSON успешно загружен")
        
        required_fields = [
            'type', 'project_id', 'private_key_id', 'private_key',
            'client_email', 'client_id', 'auth_uri', 'token_uri'
        ]
        
        missing_fields = [field for field in required_fields if field not in config]
        if missing_fields:
            print(f"❌ Отсутствуют поля: {', '.join(missing_fields)}")
            return None
            
        print("✅ Все поля присутствуют")
        return config
        
    except json.JSONDecodeError as e:
        print(f"❌ Ошибка JSON: {str(e)}")
        return None
        
    except Exception as e:
        print(f"❌ Ошибка: {type(e).__name__}: {str(e)}")
        return None

def initialize_firebase():
    """Инициализирует Firebase."""
    try:
        config = load_firebase_config()
        if not config:
            raise ValueError("Не удалось загрузить конфигурацию")
            
        if not firebase_admin._apps:
            cred = credentials.Certificate(config)
            firebase_admin.initialize_app(cred)
            print("✅ Firebase инициализирован")
            
        return firestore.client()
        
    except Exception as e:
        print(f"❌ Ошибка инициализации Firebase: {str(e)}")
        raise

# Инициализация бота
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

# Обработка команды /start
@dp.message(Command("start"))
async def start_command(message: types.Message):
    try:
        await message.reply(
            "Привет! Я твой фитнес-бот. Вот что я умею:\n"
            "/add_exercise - Добавить упражнение\n"
            "/view_exercises - Посмотреть упражнения\n"
            "/delete_exercise - Удалить упражнение\n"
            "/help - Помощь"
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /start: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработка команды /add_exercise
@dp.message(Command("add_exercise"))
async def add_exercise_command(message: types.Message, state: FSMContext):
    try:
        await state.set_state("adding_name")
        await message.reply("Введите название упражнения:")
    except Exception as e:
        logger.error(f"Ошибка в команде /add_exercise: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Сохранение названия упражнения
@dp.message(lambda message: message.text, StateFilter("adding_name"))
async def process_exercise_name(message: types.Message, state: FSMContext):
    try:
        await state.update_data(name=message.text)
        await state.set_state("adding_sets")
        await message.reply("Введите количество подходов:")
    except Exception as e:
        logger.error(f"Ошибка при сохранении названия упражнения: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Сохранение количества подходов
@dp.message(lambda message: message.text.isdigit(), StateFilter("adding_sets"))
async def process_exercise_sets(message: types.Message, state: FSMContext):
    try:
        await state.update_data(sets=int(message.text))
        await state.set_state("adding_reps")
        await message.reply("Введите количество повторений:")
    except Exception as e:
        logger.error(f"Ошибка при сохранении подходов: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Сохранение количества повторений
@dp.message(lambda message: message.text.isdigit(), StateFilter("adding_reps"))
async def process_exercise_reps(message: types.Message, state: FSMContext):
    try:
        data = await state.get_data()
        exercise_data = {
            "name": data["name"],
            "sets": data["sets"],
            "reps": int(message.text),
            "user_id": message.from_user.id
        }

        db.collection("exercises").add(exercise_data)
        await state.clear()
        await message.reply("✅ Упражнение успешно добавлено!")
    except Exception as e:
        logger.error(f"Ошибка при сохранении повторений: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработка команды /view_exercises
@dp.message(Command("view_exercises"))
async def view_exercises_command(message: types.Message):
    try:
        user_id = message.from_user.id
        exercises = list(db.collection("exercises").where("user_id", "==", user_id).stream())
        if not exercises:
            await message.reply("У вас пока нет упражнений.")
            return

        builder = InlineKeyboardBuilder()
        for exercise in exercises:
            exercise_data = exercise.to_dict()
            builder.button(
                text=exercise_data["name"],
                callback_data=f"view_{exercise.id}"
            )
        builder.adjust(2)

        await message.reply(
            "Ваши упражнения:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /view_exercises: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработка callback для просмотра упражнения
@dp.callback_query(lambda c: c.data.startswith("view_"))
async def view_exercise_callback(callback_query: types.CallbackQuery):
    try:
        exercise_id = callback_query.data.split("_")[1]
        exercise = db.collection("exercises").document(exercise_id).get()

        if not exercise.exists:
            await callback_query.answer("Упражнение не найдено.")
            return

        exercise_data = exercise.to_dict()
        await callback_query.message.edit_text(
            f"🏋️‍♂️ Упражнение: {exercise_data['name']}\n"
            f"🔢 Подходы: {exercise_data['sets']}\n"
            f"🔄 Повторения: {exercise_data['reps']}"
        )
    except Exception as e:
        logger.error(f"Ошибка при просмотре упражнения: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Обработка команды /delete_exercise
@dp.message(Command("delete_exercise"))
async def delete_exercise_command(message: types.Message):
    try:
        user_id = message.from_user.id
        exercises = list(db.collection("exercises").where("user_id", "==", user_id).stream())
        if not exercises:
            await message.reply("У вас пока нет упражнений.")
            return

        builder = InlineKeyboardBuilder()
        for exercise in exercises:
            exercise_data = exercise.to_dict()
            builder.button(
                text=exercise_data["name"],
                callback_data=f"delete_{exercise.id}"
            )
        builder.adjust(2)

        await message.reply(
            "Выберите упражнение для удаления:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /delete_exercise: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработка callback для удаления упражнения
@dp.callback_query(lambda c: c.data.startswith("delete_"))
async def delete_exercise_callback(callback_query: types.CallbackQuery):
    try:
        exercise_id = callback_query.data.split("_")[1]
        exercise = db.collection("exercises").document(exercise_id).get()
        if not exercise.exists:
            await callback_query.answer("Упражнение не найдено.")
            return

        db.collection("exercises").document(exercise_id).delete()
        await callback_query.message.edit_text("✅ Упражнение успешно удалено.")
    except Exception as e:
        logger.error(f"Ошибка при удалении упражнения: {e}", exc_info=True)
        await callback_query.answer("Произошла ошибка. Попробуйте позже.")

# Обработка команды /help
@dp.message(Command("help"))
async def help_command(message: types.Message):
    try:
        await message.reply(
            "Доступные команды:\n"
            "/add_exercise - Добавить упражнение\n"
            "/view_exercises - Посмотреть упражнения\n"
            "/delete_exercise - Удалить упражнение\n"
            "/help - Помощь"
        )
    except Exception as e:
        logger.error(f"Ошибка в команде /help: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик для админ-панели
@dp.message(Command("admin"), lambda message: is_admin(message.from_user.id))
async def admin_panel(message: types.Message):
    try:
        await message.reply(
            "👨‍💻 Панель администратора:\n\n"
            "📊 Статистика:\n"
            "/stats - Показать статистику использования\n"
            "👥 Пользователи:\n"
            "/users - Список активных пользователей\n"
            "📬 Рассылка:\n"
            "/broadcast - Отправить сообщение всем пользователям"
        )
    except Exception as e:
        logger.exception(f"Ошибка в админ-панели: {e}", exc_info=True)
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик ответа админа
@dp.message(lambda message: message.reply_to_message and is_admin(message.from_user.id))
async def admin_reply(message: types.Message):
    try:
        original_msg = message.reply_to_message.text
        user_id_match = re.search(r"ID: (\d+)", original_msg)
        
        if user_id_match:
            user_id = user_id_match.group(1)
            response = (
                f"📩 Ответ от администратора:\n\n"
                f"{message.text}\n\n"
                f"С уважением,\n{ADMIN_USERNAME}"
            )
            await bot.send_message(user_id, response)
            await message.reply("✅ Ответ отправлен пользователю.")
    except Exception as e:
        logger.error(f"Ошибка при отправке ответа админа: {e}", exc_info=True)
        await message.reply("❌ Ошибка при отправке ответа.")

# Запуск бота
async def main():
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Бот остановлен.")
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}", exc_info=True)
    finally:
        await bot.session.close()  # Закрытие сессии бота при завершении

if __name__ == "__main__":
    asyncio.run(main())


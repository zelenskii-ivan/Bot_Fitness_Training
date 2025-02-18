import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Основные настройки бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
GIGACHAT_API_KEY = os.getenv('GIGACHAT_API_KEY')
ADMIN_CHAT_ID = int(os.getenv('ADMIN_CHAT_ID', 0))

# Настройки базы данных
DATABASE_PATH = "bot_database.db"

# Настройки для анализа видео
VIDEO_SAVE_PATH = "media/videos"
PHOTO_SAVE_PATH = "media/photos"

# Создаем директории если их нет
os.makedirs(VIDEO_SAVE_PATH, exist_ok=True)
os.makedirs(PHOTO_SAVE_PATH, exist_ok=True)

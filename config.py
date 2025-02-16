import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Основные настройки
BOT_TOKEN = "7845947024:AAGIpLZLQrxWf1WJMrJiTro-FPibaMBvf3I"
ADMIN_ID = "5173483087"

# Настройки Firebase
FIREBASE_CONFIG = os.getenv('FIREBASE_CONFIG')

# Проверка обязательных переменных
if not all([BOT_TOKEN, ADMIN_ID,]):
    raise ValueError("Не все обязательные переменные окружения установлены!")

PROGRAM_TYPE = {
    "male": "Мужская",
    "female": "Женская"
}

# Настройки для донатов
DONATION_OPTIONS = {
    'small': {'amount': 100, 'description': '☕ На кофе'},
    'medium': {'amount': 300, 'description': '🏋️‍♂️ Поддержка'},
    'large': {'amount': 500, 'description': '🚀 Премиум'}
} 
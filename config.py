import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

# Настройки для донатов
DONATION_OPTIONS = {
    'small': {'amount': 100, 'description': '☕ На кофе'},
    'medium': {'amount': 300, 'description': '🏋️‍♂️ Поддержка'},
    'large': {'amount': 500, 'description': '🚀 Премиум'}
} 
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = "7845947024:AAGIpLZLQrxWf1WJMrJiTro-FPibaMBvf3I"
ADMIN_ID = "5004718978"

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
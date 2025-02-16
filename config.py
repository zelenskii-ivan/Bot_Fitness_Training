import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("7845947024:AAGIpLZLQrxWf1WJMrJiTro-FPibaMBvf3I")
ADMIN_ID = os.getenv("5004718978")

# Настройки для донатов
DONATION_OPTIONS = {
    'small': {'amount': 100, 'description': '☕ На кофе'},
    'medium': {'amount': 300, 'description': '🏋️‍♂️ Поддержка'},
    'large': {'amount': 500, 'description': '🚀 Премиум'}
} 
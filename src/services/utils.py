from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def log_user_action(user_id: int, action: str):
    """Логирование действий пользователя"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"[{timestamp}] User {user_id}: {action}")

def format_message(message: str) -> str:
    """Форматирование сообщений бота"""
    return f"🤖 {message}"

def is_admin(user_id: int, admin_ids: list) -> bool:
    """Проверка на администратора"""
    return user_id in admin_ids

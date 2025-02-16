import logging

logger = logging.getLogger(__name__)

def get_user_data(user_id: int) -> dict:
    """Временная функция для получения данных пользователя"""
    return {
        "workouts_total": 0,
        "streak_days": 0,
        "achievements": 0,
        "calories_today": 0,
        "calories_goal": 2000
    }

def save_user_data(user_id: int, data: dict) -> bool:
    """Временная функция для сохранения данных пользователя"""
    logger.info(f"Saving data for user {user_id}: {data}")
    return True

def get_workout_data(user_id: int) -> dict:
    """Временная функция для получения данных о тренировках"""
    return {
        "current_program": None,
        "completed_workouts": 0,
        "last_workout": None
    }

def save_workout_data(user_id: int, data: dict) -> bool:
    """Временная функция для сохранения данных о тренировках"""
    logger.info(f"Saving workout data for user {user_id}: {data}")
    return True
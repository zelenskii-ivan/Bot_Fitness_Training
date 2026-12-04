"""Доступ к истории и прогрессу анализа техники.

Раньше здесь были заглушки, возвращавшие пустоту. Теперь они делегируют
работу в БД (src.database.db), где анализы сохраняются таблицей
technique_analyses.
"""
from src.database.db import db


async def get_analysis_history(user_id: int, exercise: str = None) -> list:
    """История анализов техники пользователя (новые — первыми)."""
    return await db.get_technique_analyses(user_id, exercise)


async def get_progress_report(user_id: int, exercise: str = None) -> dict:
    """Сводка по прогрессу техники: средний балл, динамика, лучший результат."""
    return await db.get_progress_report(user_id, exercise)

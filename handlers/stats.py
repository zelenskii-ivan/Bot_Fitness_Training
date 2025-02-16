from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import matplotlib.pyplot as plt
import io
from datetime import datetime, timedelta
import logging

router = Router(name='stats')
logger = logging.getLogger(__name__)

@router.message(F.text == "📊 Статистика")
async def show_stats(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📈 График прогресса", callback_data="show_progress")
        builder.button(text="🎯 Достижения", callback_data="show_achievements")
        builder.button(text="📅 История тренировок", callback_data="show_history")
        builder.button(text="⚖️ Вес и замеры", callback_data="show_measurements")
        builder.adjust(1)
        
        # Временные данные вместо базы данных
        stats = {
            "workouts_total": 0,
            "streak_days": 0,
            "achievements": 0
        }
        
        await message.answer(
            f"📊 Ваша статистика:\n\n"
            f"🏋️‍♂️ Тренировок всего: {stats['workouts_total']}\n"
            f"🔥 Дней подряд: {stats['streak_days']}\n"
            f"🏆 Достижений: {stats['achievements']}\n\n"
            "Выберите раздел для подробной информации:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_stats: {e}")

@router.callback_query(F.data == "show_progress")
async def show_progress(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📊 За неделю", callback_data="progress_week")
        builder.button(text="📈 За месяц", callback_data="progress_month")
        builder.button(text="🔙 Назад", callback_data="back_to_stats")
        builder.adjust(2, 1)
        
        await callback.message.edit_text(
            "📈 Выберите период для просмотра прогресса:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_progress: {e}")

@router.callback_query(F.data == "show_achievements")
async def show_achievements(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Назад", callback_data="back_to_stats")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "🏆 Ваши достижения:\n\n"
        "• 🎯 Первая тренировка\n"
        "• 💪 5 тренировок подряд\n"
        "• 🏋️‍♂️ 10 тренировок всего\n"
        "• ⚡️ Прогресс в весах\n\n"
        "Продолжайте тренироваться, чтобы открыть новые достижения!",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "back_to_stats")
async def back_to_stats(callback: types.CallbackQuery):
    await show_stats(callback.message)

def register_handlers(dp):
    dp.include_router(router) 
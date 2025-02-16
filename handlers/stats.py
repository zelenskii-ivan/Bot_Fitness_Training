from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import matplotlib.pyplot as plt
import io
from datetime import datetime, timedelta

router = Router()

@router.message(Command("stats"))
async def stats_command(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Общая статистика", callback_data="stats_general")
    builder.button(text="💪 По упражнениям", callback_data="stats_exercises")
    builder.button(text="📈 График прогресса", callback_data="stats_graph")
    builder.adjust(1)
    
    await message.reply(
        "📊 Статистика тренировок:\n\n"
        "• Просмотр общей статистики\n"
        "• Анализ по упражнениям\n"
        "• Графики прогресса",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "stats_graph")
async def show_progress_graph(callback: types.CallbackQuery):
    # Здесь будет код для создания графика
    # Пока заглушка
    await callback.message.edit_text(
        "📈 График прогресса:\n\n"
        "В разработке..."
    )

def register_handlers(dp):
    dp.include_router(router) 
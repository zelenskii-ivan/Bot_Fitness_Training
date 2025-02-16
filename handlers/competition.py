from aiogram import Router, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database import get_user_data, db
from datetime import datetime, timedelta

router = Router()

async def get_leaderboard(exercise_type: str = None) -> str:
    """Получает таблицу лидеров"""
    users_ref = db.collection('users')
    users = users_ref.get()
    
    leaderboard_data = []
    for user in users:
        user_data = user.to_dict()
        stats = user_data.get('stats', {})
        
        if exercise_type:
            # Для конкретного упражнения
            weight = stats.get('personal_records', {}).get(exercise_type, 0)
            leaderboard_data.append({
                'name': user_data.get('name', 'Аноним'),
                'value': weight,
                'metric': 'кг'
            })
        else:
            # Общий рейтинг по тоннажу
            leaderboard_data.append({
                'name': user_data.get('name', 'Аноним'),
                'value': stats.get('total_weight', 0),
                'metric': 'кг'
            })
    
    # Сортируем по убыванию
    leaderboard_data.sort(key=lambda x: x['value'], reverse=True)
    
    # Формируем текст
    text = "🏆 Таблица лидеров:\n\n"
    for i, data in enumerate(leaderboard_data[:10], 1):
        medal = {1: '🥇', 2: '🥈', 3: '🥉'}.get(i, f'{i}.')
        text += f"{medal} {data['name']}: {data['value']} {data['metric']}\n"
    
    return text

@router.callback_query(lambda c: c.data == "show_leaderboard")
async def show_leaderboard(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="💪 Общий рейтинг", callback_data="leaderboard_total")
    builder.button(text="🏋️ Жим лежа", callback_data="leaderboard_bench")
    builder.button(text="🦵 Приседания", callback_data="leaderboard_squat")
    builder.button(text="🔙 Назад", callback_data="show_stats")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "Выберите категорию рейтинга:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(lambda c: c.data.startswith("leaderboard_"))
async def show_specific_leaderboard(callback: types.CallbackQuery):
    exercise = callback.data.split('_')[1]
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🔄 Обновить", callback_data=f"leaderboard_{exercise}")
    builder.button(text="🔙 К категориям", callback_data="show_leaderboard")
    builder.adjust(1)
    
    leaderboard_text = await get_leaderboard(exercise if exercise != 'total' else None)
    
    await callback.message.edit_text(
        leaderboard_text,
        reply_markup=builder.as_markup()
    )

# Система соревнований
@router.callback_query(lambda c: c.data == "show_competitions")
async def show_competitions(callback: types.CallbackQuery):
    competitions_ref = db.collection('competitions')
    active_competitions = competitions_ref.where('status', '==', 'active').get()
    
    text = "🏆 Активные соревнования:\n\n"
    
    if not active_competitions:
        text += "Сейчас нет активных соревнований.\n"
    else:
        for comp in active_competitions:
            comp_data = comp.to_dict()
            text += (
                f"📅 {comp_data['name']}\n"
                f"�� Цель: {comp_data['description']}\n"
                f"⏳ До {comp_data['end_date'].strftime('%d.%m.%Y')}\n\n"
            )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🎯 Участвовать", callback_data="join_competition")
    builder.button(text="📊 Результаты", callback_data="competition_results")
    builder.adjust(1)
    
    await callback.message.edit_text(
        text,
        reply_markup=builder.as_markup()
    ) 
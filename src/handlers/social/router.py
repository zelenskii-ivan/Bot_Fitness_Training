from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from src.database.db import db
from src.services.utils import format_message

router = Router()

@router.message(Command("community"))
async def cmd_community(message: Message):
    """Показать меню сообщества"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Найти партнера", callback_data="find_partner")],
        [InlineKeyboardButton(text="Мои достижения", callback_data="achievements")],
        [InlineKeyboardButton(text="Рейтинг", callback_data="leaderboard")],
        [InlineKeyboardButton(text="Поделиться прогрессом", callback_data="share_progress")]
    ])
    await message.answer("Меню сообщества:", reply_markup=keyboard)

@router.callback_query(F.data == "find_partner")
async def process_find_partner(callback: CallbackQuery):
    """Поиск партнера для тренировок"""
    user_id = callback.from_user.id
    user_location = await db.get_user_location(user_id)
    
    if not user_location:
        await callback.message.answer("Пожалуйста, укажите ваше местоположение для поиска партнеров поблизости")
        await db.set_user_state(user_id, "waiting_location")
        return
    
    # Поиск партнеров поблизости
    partners = await db.find_nearby_partners(user_location)
    if not partners:
        await callback.message.answer("К сожалению, сейчас нет доступных партнеров поблизости")
        return
    
    # Формируем список партнеров
    partner_list = "\n".join([f"- {p['username']} ({p['distance']}км)" for p in partners])
    await callback.message.answer(f"Найденные партнеры:\n{partner_list}")

@router.callback_query(F.data == "achievements")
async def process_achievements(callback: CallbackQuery):
    """Показать достижения пользователя"""
    user_id = callback.from_user.id
    achievements = await db.get_user_achievements(user_id)
    
    if not achievements:
        await callback.message.answer("У вас пока нет достижений. Продолжайте тренироваться!")
        return
    
    achievement_list = "\n".join([f"🏆 {a['title']}: {a['description']}" for a in achievements])
    await callback.message.answer(f"Ваши достижения:\n\n{achievement_list}")

@router.callback_query(F.data == "leaderboard")
async def process_leaderboard(callback: CallbackQuery):
    """Показать рейтинг пользователей"""
    leaderboard = await db.get_leaderboard()
    
    if not leaderboard:
        await callback.message.answer("Рейтинг пока пуст")
        return
    
    # Формируем топ-10
    top_users = "\n".join([
        f"{i+1}. {user['username']} - {user['points']} очков"
        for i, user in enumerate(leaderboard[:10])
    ])
    
    await callback.message.answer(f"Топ-10 пользователей:\n\n{top_users}")

@router.callback_query(F.data == "share_progress")
async def process_share_progress(callback: CallbackQuery):
    """Поделиться прогрессом"""
    user_id = callback.from_user.id
    progress = await db.get_user_progress(user_id)
    
    if not progress:
        await callback.message.answer("У вас пока нет данных о прогрессе")
        return
    
    # Формируем сообщение о прогрессе
    progress_message = (
        f"🏋️‍♂️ Мой прогресс:\n"
        f"Тренировок: {progress['workouts_count']}\n"
        f"Общее время: {progress['total_time']} часов\n"
        f"Достижения: {progress['achievements_count']}\n"
        f"Текущая серия: {progress['current_streak']} дней"
    )
    
    # Создаем кнопку для шеринга
    share_button = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Поделиться в соцсетях", url="https://t.me/share/url?url=nextstepcommunity&text=" + progress_message)
    ]])
    
    await callback.message.answer(progress_message, reply_markup=share_button) 
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from src.database.db import db
from src.services.ai.gigachat import GigaChatService
from datetime import datetime

router = Router()
gigachat = GigaChatService()

@router.message(Command("community"))
async def cmd_community(message: Message):
    """Главное меню сообщества"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤝 Найти партнера", callback_data="find_partner")],
        [InlineKeyboardButton(text="🏆 Рейтинг", callback_data="leaderboard")],
        [InlineKeyboardButton(text="📊 Поделиться прогрессом", callback_data="share_progress")],
        [InlineKeyboardButton(text="👥 Мои связи", callback_data="my_connections")],
        [InlineKeyboardButton(text="🎯 Групповые цели", callback_data="group_goals")]
    ])
    
    await message.answer(
        "👥 Добро пожаловать в сообщество Next Step!\n"
        "Выберите действие:",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "find_partner")
async def process_find_partner(callback: CallbackQuery):
    """Поиск партнера для тренировок"""
    user_id = callback.from_user.id
    
    # Получаем информацию о пользователе
    user_info = await db.get_user_info(user_id)
    
    if not user_info.get('location'):
        await callback.message.answer(
            "📍 Для поиска партнера укажите ваше местоположение (город):"
        )
        await db.set_user_state(user_id, "waiting_location")
        return
    
    # Ищем подходящих партнеров
    partners = await db.find_nearby_partners(
        location=user_info['location'],
        training_level=user_info['training_level'],
        goals=user_info['goals']
    )
    
    if not partners:
        await callback.message.answer(
            "😔 К сожалению, сейчас нет подходящих партнеров в вашем районе.\n"
            "Мы уведомим вас, когда появятся новые пользователи!"
        )
        return
    
    # Формируем список партнеров
    for partner in partners:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="👋 Связаться", callback_data=f"connect_{partner['user_id']}")],
            [InlineKeyboardButton(text="➡️ Следующий", callback_data="next_partner")]
        ])
        
        await callback.message.answer(
            f"🤝 Потенциальный партнер:\n\n"
            f"Уровень: {partner['training_level']}\n"
            f"Цели: {partner['goals']}\n"
            f"Расписание: {partner['schedule']}\n"
            f"Расстояние: {partner['distance']} км",
            reply_markup=keyboard
        )

@router.callback_query(F.data.startswith("connect_"))
async def process_connection_request(callback: CallbackQuery):
    """Обработка запроса на связь с партнером"""
    user_id = callback.from_user.id
    partner_id = int(callback.data.split("_")[1])
    
    # Создаем запрос на соединение
    await db.create_connection_request(user_id, partner_id)
    
    await callback.message.answer(
        "✅ Запрос на соединение отправлен!\n"
        "Мы уведомим вас, когда пользователь ответит."
    )

@router.callback_query(F.data == "leaderboard")
async def process_leaderboard(callback: CallbackQuery):
    """Показ рейтинга пользователей"""
    leaderboard = await db.get_leaderboard()
    
    leaderboard_text = "🏆 Топ пользователей Next Step:\n\n"
    for i, user in enumerate(leaderboard[:10], 1):
        leaderboard_text += (
            f"{i}. {user['username']}\n"
            f"   Тренировок: {user['workouts_count']}\n"
            f"   Достижений: {user['achievements_count']}\n"
            f"   Рейтинг: {user['rating']}⭐️\n\n"
        )
    
    await callback.message.answer(leaderboard_text)

@router.callback_query(F.data == "share_progress")
async def process_share_progress(callback: CallbackQuery):
    """Поделиться прогрессом"""
    user_id = callback.from_user.id
    
    # Получаем прогресс пользователя
    progress = await db.get_user_progress(user_id)
    
    # Генерируем текст с помощью GigaChat
    prompt = f"Создай мотивирующий пост о прогрессе в тренировках: {progress}"
    post_text = await gigachat.generate_response(prompt)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📱 Поделиться в соцсетях", url="https://t.me/share/url?url=nextstep_bot&text=" + post_text)],
        [InlineKeyboardButton(text="📊 Добавить статистику", callback_data="add_stats")],
        [InlineKeyboardButton(text="🖼 Добавить фото", callback_data="add_photo")]
    ])
    
    await callback.message.answer(
        f"📈 Ваш прогресс:\n\n{post_text}",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "group_goals")
async def process_group_goals(callback: CallbackQuery):
    """Групповые цели и челленджи"""
    active_challenges = await db.get_active_challenges()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎯 Создать челлендж", callback_data="create_challenge")],
        [InlineKeyboardButton(text="👥 Присоединиться", callback_data="join_challenge")]
    ])
    
    challenges_text = "🎯 Активные групповые челленджи:\n\n"
    for challenge in active_challenges:
        challenges_text += (
            f"📌 {challenge['title']}\n"
            f"👥 Участников: {challenge['participants_count']}\n"
            f"⏳ Осталось дней: {challenge['days_left']}\n\n"
        )
    
    await callback.message.answer(
        challenges_text,
        reply_markup=keyboard
    )

@router.callback_query(F.data == "my_connections")
async def process_my_connections(callback: CallbackQuery):
    """Просмотр текущих связей"""
    user_id = callback.from_user.id
    connections = await db.get_user_connections(user_id)
    
    if not connections:
        await callback.message.answer(
            "У вас пока нет активных связей.\n"
            "Используйте /find_partner чтобы найти партнеров для тренировок!"
        )
        return
    
    connections_text = "👥 Ваши текущие связи:\n\n"
    for conn in connections:
        last_active = datetime.strptime(conn['last_active'], '%Y-%m-%d %H:%M:%S')
        days_ago = (datetime.now() - last_active).days
        
        connections_text += (
            f"👤 {conn['username']}\n"
            f"📍 {conn['location']}\n"
            f"🕒 Активность: {days_ago} дней назад\n"
            f"💪 Совместных тренировок: {conn['joint_workouts']}\n\n"
        )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✉️ Написать сообщение", callback_data="send_message")],
        [InlineKeyboardButton(text="📅 Запланировать тренировку", callback_data="schedule_workout")]
    ])
    
    await callback.message.answer(
        connections_text,
        reply_markup=keyboard
    ) 
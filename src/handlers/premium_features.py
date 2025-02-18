import logging
logger = logging.getLogger(__name__)

from aiogram import Router, types, F
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.operations import db
from utils.version_control import version_control
from . import check_premium

# Импортируем все наши новые системы
from __init__ import (
    achievement_system,
    educational_content,
    workout_analyzer,
    security_system
)

router = Router(name='premium_features')

class PremiumStates(StatesGroup):
    WAITING_FOR_VIDEO = State()
    WAITING_FOR_2FA = State()
    WAITING_FOR_QUIZ_ANSWER = State()

@router.callback_query(F.data == "premium_features")
async def show_premium_features(callback: types.CallbackQuery):
    if not await check_premium(callback.from_user.id):
        await callback.answer("💎 Требуется премиум подписка", show_alert=True)
        return
        
    builder = InlineKeyboardBuilder()
    builder.button(text="🏆 Достижения", callback_data="achievements")
    builder.button(text="📚 Обучение", callback_data="education")
    builder.button(text="📊 Анализ техники", callback_data="technique_analysis")
    builder.button(text="🔐 Безопасность", callback_data="security_settings")
    builder.button(text="🔙 Главное меню", callback_data="main_menu")
    builder.adjust(2, 2, 1)
    
    await callback.message.edit_text(
        "💎 Премиум функции\n\n"
        "Выберите интересующий раздел:",
        reply_markup=builder.as_markup()
    )

# Обработчики достижений
@router.callback_query(F.data == "achievements")
async def show_achievements(callback: types.CallbackQuery):
    if not await check_premium(callback.from_user.id):
        await callback.answer("💎 Требуется премиум подписка", show_alert=True)
        return
        
    user_achievements = await achievement_system.get_user_stats(callback.from_user.id)
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🏆 Прогресс", callback_data="achievements_progress")
    builder.button(text="🎯 Доступные", callback_data="achievements_available")
    builder.button(text="🔙 Назад", callback_data="premium_features")
    builder.adjust(2, 1)
    
    text = "🏆 Ваши достижения:\n\n"
    text += f"Всего очков: {user_achievements.get('total_points', 0)}\n"
    text += f"Получено достижений: {user_achievements.get('achievements_count', 0)}\n\n"
    text += "Выберите раздел для подробной информации:"
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())

# Обработчики образовательного контента
@router.callback_query(F.data == "education")
async def show_educational_content(callback: types.CallbackQuery):
    if not await check_premium(callback.from_user.id):
        await callback.answer("💎 Требуется премиум подписка", show_alert=True)
        return
        
    builder = InlineKeyboardBuilder()
    builder.button(text="🎥 Видеоуроки", callback_data="education_videos")
    builder.button(text="📚 Статьи", callback_data="education_articles")
    builder.button(text="❓ Тесты", callback_data="education_quizzes")
    builder.button(text="🔙 Назад", callback_data="premium_features")
    builder.adjust(2, 1)
    
    await callback.message.edit_text(
        "📚 Образовательные материалы\n\n"
        "Выберите тип контента:",
        reply_markup=builder.as_markup()
    )

# Обработчики анализа техники
@router.callback_query(F.data == "technique_analysis")
async def show_technique_analysis(callback: types.CallbackQuery, state: FSMContext):
    if not await check_premium(callback.from_user.id):
        await callback.answer("💎 Требуется премиум подписка", show_alert=True)
        return
        
    builder = InlineKeyboardBuilder()
    builder.button(text="📹 Загрузить видео", callback_data="upload_technique_video")
    builder.button(text="📊 История анализов", callback_data="technique_history")
    builder.button(text="🔙 Назад", callback_data="premium_features")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "🎯 Анализ техники упражнений\n\n"
        "Загрузите видео вашего упражнения для анализа техники "
        "или просмотрите историю предыдущих анализов.",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "upload_technique_video")
async def request_technique_video(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(PremiumStates.WAITING_FOR_VIDEO)
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Отмена", callback_data="technique_analysis")
    
    await callback.message.edit_text(
        "📹 Отправьте видео выполнения упражнения\n"
        "Поддерживаемые упражнения:\n"
        "- Приседания\n"
        "- Становая тяга\n"
        "- Жим лежа",
        reply_markup=builder.as_markup()
    )

# Обработчики безопасности
@router.callback_query(F.data == "security_settings")
async def show_security_settings(callback: types.CallbackQuery):
    if not await check_premium(callback.from_user.id):
        await callback.answer("💎 Требуется премиум подписка", show_alert=True)
        return
        
    user_2fa = await security_system.get_user_2fa_secret(callback.from_user.id)
    
    builder = InlineKeyboardBuilder()
    builder.button(
        text=f"🔐 2FA {'✅' if user_2fa else '❌'}", 
        callback_data="toggle_2fa"
    )
    builder.button(text="💾 Резервная копия", callback_data="create_backup")
    builder.button(text="🔙 Назад", callback_data="premium_features")
    builder.adjust(2, 1)
    
    await callback.message.edit_text(
        "🔐 Настройки безопасности\n\n"
        f"Двухфакторная аутентификация: {'Включена ✅' if user_2fa else 'Выключена ❌'}\n\n"
        "Выберите действие:",
        reply_markup=builder.as_markup()
    )

# Обработчики состояний
@router.message(PremiumStates.WAITING_FOR_VIDEO, F.video)
async def process_technique_video(message: types.Message, state: FSMContext):
    video = message.video
    file_id = video.file_id
    
    # Скачиваем видео
    file = await message.bot.get_file(file_id)
    file_path = file.file_path
    
    # Анализируем технику
    analysis = await workout_analyzer.analyze_technique(file_path, "unknown_exercise")
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Подробный отчет", callback_data="technique_report")
    builder.button(text="🔙 Назад", callback_data="technique_analysis")
    builder.adjust(1)
    
    await state.clear()
    await message.answer(
        "🎯 Анализ техники выполнен!\n\n"
        f"Общая оценка: {analysis.get('score', 0)*100:.1f}%\n\n"
        "Рекомендации:\n" +
        "\n".join(f"- {rec}" for rec in analysis.get('recommendations', [])),
        reply_markup=builder.as_markup()
    )

# Добавляем обработчики ошибок
@router.error()
async def error_handler(update: types.Update, exception: Exception):
    logger.error(f"Error handling update {update}: {exception}")
    # Отправляем сообщение об ошибке пользователю
    if update.callback_query:
        await update.callback_query.answer(
            "Произошла ошибка. Попробуйте позже.",
            show_alert=True
        ) 
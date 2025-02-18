from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging
from aiogram.types import Message
from aiogram.filters import Command
from src.database.db import db

router = Router(name='help')
logger = logging.getLogger(__name__)

@router.message(F.text == "❓ Помощь")
async def show_help(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Как пользоваться", callback_data="help_usage")
        builder.button(text="❗️ Частые вопросы", callback_data="help_faq")
        builder.button(text="💬 Написать в поддержку", url="https://t.me/Zelenskii_ivan")
        builder.adjust(1)
        
        await message.answer(
            "❓ Раздел помощи:\n\n"
            "• Инструкции по использованию\n"
            "• Ответы на частые вопросы\n"
            "• Связь с поддержкой\n\n"
            "Выберите нужный раздел:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_help: {e}")

@router.callback_query(F.data == "help_usage")
async def show_usage(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="🔙 Назад", callback_data="back_to_help")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "📝 Как пользоваться ботом:\n\n"
            "1. Программа тренировок:\n"
            "   • Выберите программу (М/Ж)\n"
            "   • Следуйте указаниям\n"
            "   • Отмечайте прогресс\n\n"
            "2. Питание:\n"
            "   • Ведите дневник питания\n"
            "   • Следите за КБЖУ\n"
            "   • Получайте рекомендации\n\n"
            "3. Статистика:\n"
            "   • Следите за прогрессом\n"
            "   • Получайте достижения\n"
            "   • Анализируйте результаты",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_usage: {e}")

@router.callback_query(F.data == "help_faq")
async def show_faq(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="🔙 Назад", callback_data="back_to_help")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "❗️ Частые вопросы:\n\n"
            "1. Как начать тренировки?\n"
            "   • Нажмите '🏋️‍♂️ Программа тренировок'\n"
            "   • Выберите подходящую программу\n\n"
            "2. Как следить за питанием?\n"
            "   • Используйте '🍽 Трекер питания'\n"
            "   • Записывайте приемы пищи\n\n"
            "3. Как получить премиум?\n"
            "   • Нажмите '💎 Премиум'\n"
            "   • Выберите способ оплаты\n\n"
            "4. Нужна помощь?\n"
            "   • Напишите в поддержку",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_faq: {e}")

@router.callback_query(F.data == "back_to_help")
async def back_to_help(callback: types.CallbackQuery):
    await show_help(callback.message)

@router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработка команды /start"""
    user_id = message.from_user.id
    username = message.from_user.username
    
    # Добавляем пользователя в базу данных
    await db.add_user(user_id, username)
    
    welcome_text = (
        "👋 Привет! Я бот Next Step - ваш персональный помощник в фитнесе!\n\n"
        "🏋️‍♂️ Что я умею:\n"
        "- Анализировать технику упражнений по видео\n"
        "- Составлять планы питания и тренировок\n"
        "- Отслеживать прогресс и вести статистику\n"
        "- Помогать найти партнеров для тренировок\n\n"
        "Используйте /help для получения списка всех команд"
    )
    
    await message.answer(welcome_text)

@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработка команды /help"""
    help_text = (
        "🤖 Доступные команды:\n\n"
        "Тренировки:\n"
        "/analyze_technique - Анализ техники упражнения\n"
        "/training_plan - Составить план тренировок\n\n"
        "Питание:\n"
        "/meal_plan - Составить план питания\n"
        "/track_meal - Записать прием пищи\n\n"
        "Статистика:\n"
        "/stats - Общая статистика\n"
        "/progress - Ваш прогресс\n\n"
        "Сообщество:\n"
        "/community - Найти партнеров\n\n"
        "Дополнительно:\n"
        "/premium - Премиум функции\n"
        "/help - Это сообщение"
    )
    
    await message.answer(help_text)

@router.message(Command("premium"))
async def cmd_premium(message: Message):
    """Информация о премиум функциях"""
    premium_text = (
        "✨ Премиум функции Next Step:\n\n"
        "🎯 Расширенный анализ техники:\n"
        "- Детальный разбор каждого движения\n"
        "- Персональные рекомендации от ИИ\n\n"
        "🍽 Продвинутое планирование питания:\n"
        "- Индивидуальные планы от диетологов\n"
        "- Интеграция с сервисами доставки еды\n\n"
        "📊 Подробная аналитика:\n"
        "- Графики прогресса\n"
        "- Прогнозирование результатов\n\n"
        "👥 Расширенные социальные функции:\n"
        "- Приоритетный поиск партнеров\n"
        "- Закрытое сообщество\n\n"
        "💰 Стоимость: $9.99/месяц\n\n"
        "Для подключения напишите @next_step_support"
    )
    
    await message.answer(premium_text)

@router.message(F.text.contains('привет'))
async def handle_hello(message: Message):
    """Обработка приветствия"""
    await message.answer("Привет! Используйте /help для получения списка команд.") 
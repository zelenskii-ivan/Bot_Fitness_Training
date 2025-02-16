from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging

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
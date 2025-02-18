from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
import sys
import os
from .training import show_training_program  # Добавляем этот импорт
import logging

# Добавляем родительскую директорию в путь для импорта
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ADMIN_ID

router = Router(name='admin')

# Настройка логирования
logger = logging.getLogger(__name__)

@router.message(Command("start"))
async def start_command(message: types.Message):
    builder = ReplyKeyboardBuilder()
    # Основные функции
    builder.button(text="🏋️‍♂️ Программа тренировок")
    builder.button(text="📊 Статистика")
    builder.button(text="🍽 Трекер питания")
    builder.button(text="⚖️ Вес и замеры")
    # Дополнительные функции
    builder.button(text="🎯 Мои цели")
    builder.button(text="⏰ Напоминания")
    builder.button(text="🏆 Соревнования")
    builder.button(text="👥 Социальные сети")
    # Вспомогательные функции
    builder.button(text="💖 Поддержать")
    builder.button(text="ℹ️ Помощь")
    builder.adjust(2, 2, 2, 2, 2)  # По 2 кнопки в ряд
    
    await message.answer(
        "👋 Добро пожаловать в NextStep Fitness Bot!\n\n"
        "🎯 Здесь вы можете:\n"
        "• Следить за тренировками\n"
        "• Отслеживать питание\n"
        "• Контролировать прогресс\n"
        "• Участвовать в соревнованиях\n\n"
        "Выберите нужный раздел в меню:",
        reply_markup=builder.as_markup(resize_keyboard=True)
    )

@router.message(F.text == "🏋️‍♂️ Программа тренировок")
async def handle_training(message: types.Message):
    logger.info("Training program button pressed")
    await show_training_program(message)

@router.message(F.text == "💖 Поддержать")
async def handle_support(message: types.Message):
    logger.info("Support button pressed")
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 Банковская карта", callback_data="donate_card")
    builder.button(text="🥝 QIWI", url="https://qiwi.com/n/ZELENSKIIIVAN")
    builder.button(text="💰 Криптовалюта", callback_data="donate_crypto")
    builder.button(text="🤝 Партнерство", callback_data="donate_partnership")
    builder.adjust(1)
    
    await message.answer(
        "💖 Поддержка проекта\n\n"
        "Выберите удобный способ поддержки:\n\n"
        "• Разовый платеж\n"
        "• Ежемесячная подписка\n"
        "• Партнерское сотрудничество\n\n"
        "Ваша поддержка помогает развивать проект!",
        reply_markup=builder.as_markup()
    )

@router.message(F.text == "📊 Статистика")
async def show_statistics(message: types.Message):
    await message.answer("Ваша статистика:", reply_markup=get_stats_keyboard())

@router.message(F.text == "🍽 Трекер питания")
async def show_meal_tracker(message: types.Message):
    await message.answer("Трекер питания:", reply_markup=get_meal_keyboard())

@router.message(F.text == "⚖️ Вес и замеры")
async def show_measurements(message: types.Message):
    await message.answer("Вес и замеры:", reply_markup=get_measurements_keyboard())

# Вспомогательные функции для клавиатур
def get_training_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Текущая программа", callback_data="show_program")
    builder.button(text="➕ Добавить тренировку", callback_data="add_workout")
    builder.button(text="📊 История тренировок", callback_data="workout_history")
    builder.adjust(1)
    return builder.as_markup()

def get_stats_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="📈 Прогресс", callback_data="show_progress")
    builder.button(text="🎯 Достижения", callback_data="achievements")
    builder.adjust(1)
    return builder.as_markup()

def get_meal_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="🍳 Добавить приём пищи", callback_data="add_meal")
    builder.button(text="📊 Статистика питания", callback_data="meal_stats")
    builder.adjust(1)
    return builder.as_markup()

def get_measurements_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="⚖️ Добавить замер", callback_data="add_measurement")
    builder.button(text="📊 История замеров", callback_data="measurement_history")
    builder.adjust(1)
    return builder.as_markup()

@router.message(Command("admin"))
async def admin_command(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Статистика", callback_data="admin_stats")
    builder.button(text="📢 Рассылка", callback_data="admin_broadcast")
    builder.adjust(1)
    
    await message.answer("👨‍💼 Панель администратора", reply_markup=builder.as_markup())

@router.callback_query(F.data == "edit_program")
async def edit_program(callback: types.CallbackQuery):
    if str(callback.from_user.id) != ADMIN_ID:
        await callback.answer("❌ У вас нет доступа к этой функции.")
        return
        
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Добавить упражнение", callback_data="add_exercise")
    builder.button(text="✏️ Изменить существующее", callback_data="modify_exercise")
    builder.button(text="❌ Удалить упражнение", callback_data="delete_exercise")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "✏️ Редактирование программы:\n\n"
        "Выберите действие:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "program_male")
async def male_program(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="💪 Набор массы", callback_data="male_mass")
    builder.button(text="🏃‍♂️ Похудение", callback_data="male_cut")
    builder.button(text="🎯 Поддержание", callback_data="male_maintain")
    builder.button(text="🔙 Назад", callback_data="back_to_programs")
    builder.adjust(2, 1, 1)
    
    await callback.message.edit_text(
        "👨 Мужская программа тренировок\n\n"
        "Выберите цель тренировок:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "program_female")
async def female_program(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="🏋️‍♀️ Набор мышечной массы", callback_data="female_mass")
    builder.button(text="💃 Похудение", callback_data="female_cut")
    builder.button(text="⚖️ Поддержание", callback_data="female_maintain")
    builder.button(text="🔙 Назад", callback_data="back_to_programs")
    builder.adjust(2, 1, 1)
    
    await callback.message.edit_text(
        "👩 Женская программа тренировок\n\n"
        "Выберите цель тренировок:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "back_to_programs")
async def back_to_programs(callback: types.CallbackQuery):
    await show_training_program(callback.message)

# Обработчики для конкретных программ
@router.callback_query(F.data.startswith("male_"))
async def show_male_program(callback: types.CallbackQuery):
    program_type = callback.data.split("_")[1]
    programs = {
        "mass": "Программа для набора массы",
        "cut": "Программа для похудения",
        "maintain": "Программа для поддержания формы"
    }
    
    text = f"👨 Мужская программа - {programs[program_type]}\n\n"
    # Здесь добавьте конкретную программу тренировок
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Начать программу", callback_data=f"start_male_{program_type}")
    builder.button(text="🔙 Назад", callback_data="program_male")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("female_"))
async def show_female_program(callback: types.CallbackQuery):
    program_type = callback.data.split("_")[1]
    programs = {
        "mass": "Программа для набора мышечной массы",
        "cut": "Программа для похудения",
        "maintain": "Программа для поддержания формы"
    }
    
    text = f"👩 Женская программа - {programs[program_type]}\n\n"
    # Здесь добавьте конкретную программу тренировок
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Начать программу", callback_data=f"start_female_{program_type}")
    builder.button(text="🔙 Назад", callback_data="program_female")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())

def register_handlers(dp):
    dp.include_router(router) 
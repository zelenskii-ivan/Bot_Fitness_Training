from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
import logging
import sys
import os
from handlers.premium import check_premium
from utils.version_control import version_control

# Добавляем родительскую директорию в путь для импортов
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from workout_data import male_workout_data, female_workout_data

router = Router(name='training')
logger = logging.getLogger(__name__)

@router.message(Command("start"))
async def start_command(message: types.Message):
    keyboard = [
        [
            KeyboardButton(text="🏋️‍♂️ Программа тренировок"),
            KeyboardButton(text="🍽 Трекер питания")
        ],
        [
            KeyboardButton(text="📊 Статистика"),
            KeyboardButton(text="💎 Премиум")
        ],
        [
            KeyboardButton(text="💖 Поддержать"),
            KeyboardButton(text="❓ Помощь")
        ],
        [
            KeyboardButton(text="👥 Социальные сети")
        ]
    ]
    
    reply_markup = ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )
    
    await message.answer(
        "👋 Добро пожаловать в NextStep!\n\n"
        "• Тренируйтесь по готовым программам\n"
        "• Следите за своим прогрессом\n"
        "• Получайте рекомендации по питанию\n"
        "• Достигайте своих целей\n\n"
        "Выберите нужный раздел в меню:",
        reply_markup=reply_markup
    )

@router.message(F.text == "🏋️‍♂️ Программа тренировок")
async def show_training_program(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="👨 Мужская программа", callback_data="program_male")
    builder.button(text="👩 Женская программа", callback_data="program_female")
    builder.button(text="📝 Мои тренировки", callback_data="my_workouts")
    builder.button(text="📊 Прогресс", callback_data="workout_progress")
    builder.adjust(2, 2)
    
    await message.answer(
        "🏋️‍♂️ Программа тренировок\n\n"
        "Выберите программу тренировок или перейдите к своим тренировкам:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "program_male")
async def show_male_programs(callback: types.CallbackQuery):
    logger.info("Male program selected")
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
async def show_female_programs(callback: types.CallbackQuery):
    logger.info("Female program selected")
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
    builder = InlineKeyboardBuilder()
    builder.button(text="👨 Мужская программа", callback_data="program_male")
    builder.button(text="👩 Женская программа", callback_data="program_female")
    builder.button(text="📝 Мои тренировки", callback_data="my_workouts")
    builder.button(text="📊 Прогресс", callback_data="workout_progress")
    builder.button(text="🎯 Установить цель", callback_data="set_goal")
    builder.button(text="🏋️‍♂️ Индивидуальная программа", callback_data="individual_program")
    builder.adjust(2, 2, 1)
    
    await callback.message.edit_text(
        "🏋️‍♂️ Программа тренировок\n\n"
        "Выберите программу тренировок в зависимости от пола "
        "или перейдите к вашим текущим тренировкам:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith(("male_", "female_")))
async def show_specific_program(callback: types.CallbackQuery):
    logger.info(f"Selected program: {callback.data}")
    program_type, goal = callback.data.split('_')
    workout_data = male_workout_data if program_type == "male" else female_workout_data
    
    text = f"{'👨' if program_type == 'male' else '👩'} Программа - {goal}\n\n"
    for day, exercises in workout_data.items():
        text += f"📅 {day}:\n"
        for ex in exercises:
            text += f"• {ex.name}: {ex.sets}x{ex.reps} ({ex.weight}кг)\n"
        text += "\n"
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Начать программу", callback_data=f"start_{callback.data}")
    builder.button(text="🔙 Назад", callback_data=f"program_{program_type}")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())

@router.callback_query(F.data == "individual_program")
async def show_individual_program(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    
    if not await check_premium(user_id, "individual_program"):
        builder = InlineKeyboardBuilder()
        builder.button(text="💎 Получить премиум", callback_data="get_premium")
        builder.button(text="🔙 Назад", callback_data="back_to_training")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "⭐️ Индивидуальные программы доступны только в премиум-версии!\n\n"
            "Преимущества:\n"
            "• Учет ваших целей\n"
            "• Адаптация под уровень\n"
            "• Корректировка нагрузок\n"
            "• Консультации тренера",
            reply_markup=builder.as_markup()
        )
        return
    
    # Код для премиум-пользователей
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Заполнить анкету", callback_data="fill_program_form")
    builder.button(text="👨‍🏫 Консультация", callback_data="program_consult")
    builder.button(text="🔙 Назад", callback_data="back_to_training")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "🏋️‍♂️ Индивидуальная программа\n\n"
        "• Заполните анкету\n"
        "• Укажите свои цели\n"
        "• Получите персональный план",
        reply_markup=builder.as_markup()
    )

def get_program_description(program_id: str) -> str:
    """Возвращает описание программы тренировок"""
    programs = {
        "male_mass": (
            "Программа для набора мышечной массы:\n\n"
            "• Тренировки 3-4 раза в неделю\n"
            "• Акцент на базовые упражнения\n"
            "• Прогрессивная нагрузка\n"
            "• Питание с профицитом калорий"
        ),
        "male_cut": (
            "Программа для похудения:\n\n"
            "• Тренировки 4-5 раз в неделю\n"
            "• Кардио + силовые тренировки\n"
            "• Контроль питания\n"
            "• Дефицит калорий"
        ),
        "male_maintain": (
            "Программа для поддержания формы:\n\n"
            "• Тренировки 3 раза в неделю\n"
            "• Баланс силовых и кардио\n"
            "• Сбалансированное питание"
        ),
        "female_mass": (
            "Программа для набора мышечной массы:\n\n"
            "• Тренировки 3-4 раза в неделю\n"
            "• Акцент на силовые упражнения\n"
            "• Постепенное увеличение нагрузки\n"
            "• Правильное питание"
        ),
        "female_cut": (
            "Программа для похудения:\n\n"
            "• Тренировки 4-5 раз в неделю\n"
            "• Интервальные тренировки\n"
            "• Силовые упражнения\n"
            "• Контроль питания"
        ),
        "female_maintain": (
            "Программа для поддержания формы:\n\n"
            "• Тренировки 3 раза в неделю\n"
            "• Функциональные тренировки\n"
            "• Сбалансированное питание"
        )
    }
    return programs.get(program_id, "Описание программы в разработке")

@router.callback_query(F.data == "my_workouts")
async def show_my_workouts(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Текущая тренировка", callback_data="current_workout")
        builder.button(text="📅 Календарь тренировок", callback_data="workout_calendar")
        builder.button(text="📊 Мой прогресс", callback_data="my_progress")
        builder.button(text="🔙 Назад", callback_data="back_to_training")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "📝 Мои тренировки\n\n"
            "• Просматривайте текущую тренировку\n"
            "• Отслеживайте календарь занятий\n"
            "• Следите за своим прогрессом\n\n"
            "Выберите нужный раздел:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_my_workouts: {e}")

@router.callback_query(F.data == "current_workout")
async def show_current_workout(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="✅ Отметить выполнение", callback_data="mark_workout_done")
        builder.button(text="⏱ Таймер отдыха", callback_data="rest_timer")
        builder.button(text="🔙 Назад", callback_data="my_workouts")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "🏋️‍♂️ Текущая тренировка:\n\n"
            "День 1 - Грудь и трицепс\n\n"
            "1. Жим штанги лежа\n"
            "   4 подхода, 8-12 повторений\n\n"
            "2. Разведение гантелей\n"
            "   3 подхода, 12-15 повторений\n\n"
            "3. Отжимания на брусьях\n"
            "   3 подхода до отказа\n\n"
            "4. Французский жим\n"
            "   3 подхода, 12-15 повторений",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_current_workout: {e}")

@router.callback_query(F.data == "back_to_training")
async def back_to_training(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="👨 Мужская программа", callback_data="program_male")
        builder.button(text="👩 Женская программа", callback_data="program_female")
        builder.button(text="📝 Мои тренировки", callback_data="my_workouts")
        builder.button(text="📊 Прогресс", callback_data="workout_progress")
        builder.adjust(2, 2)
        
        await callback.message.edit_text(
            "🏋️‍♂️ Программа тренировок\n\n"
            "Выберите программу тренировок или перейдите к своим тренировкам:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in back_to_training: {e}")

@router.callback_query(F.data == "mark_workout_done")
async def mark_workout_done(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Следующая тренировка", callback_data="next_workout")
        builder.button(text="🔙 Назад", callback_data="current_workout")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "✅ Тренировка отмечена как выполненная!\n\n"
            "Отличная работа! Продолжайте в том же духе.\n"
            "Следующая тренировка: День 2 - Спина и бицепс",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in mark_workout_done: {e}")

@router.callback_query(F.data == "workout_progress")
async def show_workout_progress(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📊 За неделю", callback_data="progress_week")
        builder.button(text="📈 За месяц", callback_data="progress_month")
        builder.button(text="📅 За все время", callback_data="progress_all")
        builder.button(text="🔙 Назад", callback_data="back_to_training")
        builder.adjust(2, 1, 1)
        
        await callback.message.edit_text(
            "📊 Прогресс тренировок\n\n"
            "Статистика:\n"
            "• Тренировок выполнено: 0\n"
            "• Дней подряд: 0\n"
            "• Любимое упражнение: -\n"
            "• Общее время: 0 часов\n\n"
            "Выберите период для детальной статистики:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_workout_progress: {e}")
        await callback.message.edit_text(
            "❌ Произошла ошибка. Попробуйте позже.",
            reply_markup=InlineKeyboardBuilder().button(
                text="🔙 Назад", callback_data="back_to_training"
            ).as_markup()
        )

@router.callback_query(F.data.startswith("progress_"))
async def show_progress_period(callback: types.CallbackQuery):
    try:
        period = callback.data.replace("progress_", "")
        builder = InlineKeyboardBuilder()
        builder.button(text="📊 Подробнее", callback_data=f"progress_detail_{period}")
        builder.button(text="🔙 Назад", callback_data="workout_progress")
        builder.adjust(1)
        
        period_text = {
            "week": "за неделю",
            "month": "за месяц",
            "all": "за все время"
        }
        
        await callback.message.edit_text(
            f"📈 Ваш прогресс {period_text[period]}:\n\n"
            "Тренировки:\n"
            "• Выполнено: 0\n"
            "• Пропущено: 0\n"
            "• Эффективность: 0%\n\n"
            "Упражнения:\n"
            "• Всего подходов: 0\n"
            "• Общий вес: 0 кг\n"
            "• Любимое: -\n\n"
            "Время:\n"
            "• Тренировок: 0 часов\n"
            "• Среднее: 0 минут",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_progress_period: {e}")
        await callback.message.edit_text(
            "❌ Произошла ошибка. Попробуйте позже.",
            reply_markup=InlineKeyboardBuilder().button(
                text="🔙 Назад", callback_data="workout_progress"
            ).as_markup()
        )

version_control.create_backup('v1.0.0') 
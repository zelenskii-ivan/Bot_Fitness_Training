from datetime import datetime, timedelta
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from workout_data import male_workout_data, female_workout_data, male_days, female_days
from config import PROGRAM_TYPE
from logger import logger

# Глобальные переменные (будут импортироваться из bot.py)
current_program = {}

# Обработчики выбора программы
async def show_program_choice(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="👨 Мужская программа", callback_data="program_male")
    builder.button(text="👩 Женская программа", callback_data="program_female")
    builder.adjust(1)
    
    await message.reply(
        "Выберите программу тренировок:",
        reply_markup=builder.as_markup()
    )

async def process_program_choice(callback: types.CallbackQuery):
    program_type = callback.data.split("_")[1]
    user_id = str(callback.from_user.id)
    
    current_program[user_id] = program_type
    days = male_days if program_type == "male" else female_days
    
    builder = InlineKeyboardBuilder()
    for day in days:
        builder.button(text=day, callback_data=f"day_{day}")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "Выберите день тренировки:",
        reply_markup=builder.as_markup()
    )

# Обработчики упражнений
async def show_day_exercises(callback: types.CallbackQuery):
    try:
        user_id = str(callback.from_user.id)
        day_name = callback.data.split("_")[1]
        
        program = male_workout_data if current_program.get(user_id) == "male" else female_workout_data
        
        if day_name in program:
            exercises = program[day_name]
            message_text = f"🗓 {day_name}:\n\n"
            
            for i, exercise in enumerate(exercises, 1):
                message_text += (
                    f"{i}. {exercise.name}\n"
                    f"   Подходы: {exercise.sets}\n"
                    f"   Повторения: {exercise.reps}\n"
                    f"   Вес: {exercise.weight} кг\n\n"
                )
                
            builder = InlineKeyboardBuilder()
            for i, exercise in enumerate(exercises, 1):
                builder.button(
                    text=f"✏️ {exercise.name}", 
                    callback_data=f"edit_{day_name}_{i-1}"
                )
            builder.adjust(1)
            
            await callback.message.edit_text(
                message_text,
                reply_markup=builder.as_markup()
            )
    except Exception as e:
        logger.error(f"Ошибка при показе упражнений: {e}")
        await callback.answer("Произошла ошибка. Попробуйте позже.")

# Обработчики редактирования
async def edit_exercise(callback: types.CallbackQuery):
    try:
        user_id = str(callback.from_user.id)
        _, day_name, exercise_idx = callback.data.split("_")
        exercise_idx = int(exercise_idx)
        
        program = male_workout_data if current_program.get(user_id) == "male" else female_workout_data
        
        if day_name in program:
            exercise = program[day_name][exercise_idx]
            
            builder = InlineKeyboardBuilder()
            builder.button(text="Вес", callback_data=f"change_weight_{day_name}_{exercise_idx}")
            builder.button(text="Повторения", callback_data=f"change_reps_{day_name}_{exercise_idx}")
            builder.adjust(2)
            
            await callback.message.edit_text(
                f"📝 Редактирование упражнения: {exercise.name}\n"
                f"Текущий вес: {exercise.weight} кг\n"
                f"Текущие повторения: {exercise.reps}\n\n"
                "Что хотите изменить?",
                reply_markup=builder.as_markup()
            )
    except Exception as e:
        logger.error(f"Ошибка при редактировании: {e}")
        await callback.answer("Произошла ошибка. Попробуйте позже.")

# Обработчики изменения веса и повторений
async def process_weight_change(callback: types.CallbackQuery, state: FSMContext):
    try:
        _, day_name, exercise_idx = callback.data.split("_")[1:]
        await state.update_data(day=day_name, idx=int(exercise_idx), edit_type="weight")
        await state.set_state("waiting_for_weight")
        
        await callback.message.edit_text(
            "Введите новый вес (в кг):",
            reply_markup=None
        )
    except Exception as e:
        logger.error(f"Ошибка при изменении веса: {e}")
        await callback.answer("Произошла ошибка. Попробуйте позже.")

async def process_reps_change(callback: types.CallbackQuery, state: FSMContext):
    try:
        _, day_name, exercise_idx = callback.data.split("_")[1:]
        await state.update_data(day=day_name, idx=int(exercise_idx), edit_type="reps")
        await state.set_state("waiting_for_reps")
        
        await callback.message.edit_text(
            "Введите новое количество повторений:",
            reply_markup=None
        )
    except Exception as e:
        logger.error(f"Ошибка при изменении повторений: {e}")
        await callback.answer("Произошла ошибка. Попробуйте позже.")

# Обработчики сохранения новых значений
async def save_new_weight(message: types.Message, state: FSMContext):
    try:
        new_weight = float(message.text)
        data = await state.get_data()
        user_id = str(message.from_user.id)
        
        program = male_workout_data if current_program.get(user_id) == "male" else female_workout_data
        
        exercise = program[data['day']][data['idx']]
        exercise.completed_weight = new_weight
        
        await message.reply(
            f"✅ Вес обновлен!\n"
            f"Упражнение: {exercise.name}\n"
            f"Новый вес: {new_weight} кг"
        )
        await state.clear()
        
    except ValueError:
        await message.reply("Пожалуйста, введите корректное число.")
    except Exception as e:
        logger.error(f"Ошибка при сохранении веса: {e}")
        await message.reply("Произошла ошибка. Попробуйте позже.")

async def save_new_reps(message: types.Message, state: FSMContext):
    try:
        new_reps = int(message.text)
        data = await state.get_data()
        user_id = str(message.from_user.id)
        
        program = male_workout_data if current_program.get(user_id) == "male" else female_workout_data
        
        exercise = program[data['day']][data['idx']]
        exercise.completed_reps = new_reps
        
        await message.reply(
            f"✅ Количество повторений обновлено!\n"
            f"Упражнение: {exercise.name}\n"
            f"Новые повторения: {new_reps}"
        )
        await state.clear()
        
    except ValueError:
        await message.reply("Пожалуйста, введите целое число.")
    except Exception as e:
        logger.error(f"Ошибка при сохранении повторений: {e}")
        await message.reply("Произошла ошибка. Попробуйте позже.")

# Обработчик календаря
async def calendar_command(message: types.Message):
    try:
        user_id = str(message.from_user.id)
        today = datetime.now()
        
        program_type = current_program.get(user_id, "male")
        program = male_workout_data if program_type == "male" else female_workout_data
        days = male_days if program_type == "male" else female_days
        
        calendar_text = f"📅 Календарь тренировок ({PROGRAM_TYPE[program_type]} программа):\n\n"
        
        start_week = today - timedelta(days=today.weekday())
        
        for i in range(7):
            current_date = start_week + timedelta(days=i)
            day_name = current_date.strftime("%A")
            day_name_ru = {
                "Monday": "Понедельник",
                "Tuesday": "Вторник",
                "Wednesday": "Среда",
                "Thursday": "Четверг",
                "Friday": "Пятница",
                "Saturday": "Суббота",
                "Sunday": "Воскресенье"
            }[day_name]
            
            if day_name_ru in days:
                exercises = program[day_name_ru]
                exercise_names = [ex.name for ex in exercises]
                status = "✅" if current_date.date() < today.date() else "⏳"
            else:
                exercise_names = ["Отдых"]
                status = "💤"
                
            calendar_text += f"{status} {day_name_ru}: {', '.join(exercise_names)}\n"
        
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Запланировать", callback_data="schedule_workout")
        builder.button(text="🔄 Обновить", callback_data="refresh_calendar")
        builder.adjust(2)
        
        await message.reply(calendar_text, reply_markup=builder.as_markup())
        
    except Exception as e:
        logger.error(f"Ошибка в команде /calendar: {e}")
        await message.reply("Произошла ошибка. Попробуйте позже.") 
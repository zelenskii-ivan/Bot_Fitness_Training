from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from src.database.db import db
from src.services.ai.gigachat import GigaChatService
import matplotlib.pyplot as plt
import pandas as pd
from io import BytesIO
from datetime import datetime, timedelta

router = Router()
gigachat = GigaChatService()

@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Главное меню статистики"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Общая статистика", callback_data="stats_general")],
        [InlineKeyboardButton(text="💪 Прогресс упражнений", callback_data="stats_exercises")],
        [InlineKeyboardButton(text="🍽 Анализ питания", callback_data="stats_nutrition")],
        [InlineKeyboardButton(text="📈 Прогнозы", callback_data="stats_predictions")],
        [InlineKeyboardButton(text="🎯 Достижение целей", callback_data="stats_goals")]
    ])
    
    await message.answer(
        "📊 Выберите тип статистики:",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "stats_general")
async def process_general_stats(callback: CallbackQuery):
    """Общая статистика тренировок"""
    user_id = callback.from_user.id
    
    # Получаем данные о тренировках
    workouts = await db.get_user_workouts(user_id)
    
    if not workouts:
        await callback.message.answer("У вас пока нет записанных тренировок")
        return
    
    # Создаем DataFrame
    df = pd.DataFrame(workouts)
    
    # Готовим графики
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 12))
    
    # График количества тренировок по дням
    df['date'].value_counts().sort_index().plot(ax=ax1)
    ax1.set_title('Количество тренировок по дням')
    
    # График длительности тренировок
    df['duration'].plot(kind='bar', ax=ax2)
    ax2.set_title('Длительность тренировок (минуты)')
    
    # Сохраняем график
    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    
    # Собираем текстовую статистику
    total_workouts = len(workouts)
    total_time = df['duration'].sum()
    avg_duration = df['duration'].mean()
    
    stats_text = (
        f"📊 Общая статистика:\n\n"
        f"Всего тренировок: {total_workouts}\n"
        f"Общее время: {total_time} минут\n"
        f"Средняя длительность: {avg_duration:.1f} минут\n"
        f"Регулярность: {(total_workouts/30):.1f} тренировок в месяц"
    )
    
    await callback.message.answer_photo(buf, caption=stats_text)

@router.callback_query(F.data == "stats_exercises")
async def process_exercise_stats(callback: CallbackQuery):
    """Статистика по упражнениям"""
    user_id = callback.from_user.id
    exercises = await db.get_exercise_history(user_id)
    
    if not exercises:
        await callback.message.answer("У вас пока нет записанных упражнений")
        return
    
    df = pd.DataFrame(exercises)
    
    # График прогресса для каждого упражнения
    for exercise in df['name'].unique():
        exercise_data = df[df['name'] == exercise]
        
        plt.figure(figsize=(10, 6))
        plt.plot(exercise_data['date'], exercise_data['weight'])
        plt.title(f'Прогресс в {exercise}')
        plt.xlabel('Дата')
        plt.ylabel('Вес (кг)')
        
        buf = BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        
        # Анализ прогресса через GigaChat
        prompt = f"Проанализируй прогресс в упражнении {exercise}: {exercise_data.to_dict()}"
        analysis = await gigachat.generate_response(prompt)
        
        await callback.message.answer_photo(
            buf,
            caption=f"💪 {exercise}:\n\n{analysis}"
        )
        plt.close()

@router.callback_query(F.data == "stats_nutrition")
async def process_nutrition_stats(callback: CallbackQuery):
    """Анализ питания"""
    user_id = callback.from_user.id
    meals = await db.get_user_meals(user_id)
    
    if not meals:
        await callback.message.answer("У вас пока нет записей о питании")
        return
    
    df = pd.DataFrame(meals)
    
    # График калорий по дням
    plt.figure(figsize=(10, 6))
    df.groupby('date')['calories'].sum().plot()
    plt.title('Калории по дням')
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    
    # Анализ питания через GigaChat
    prompt = "Проанализируй питание и дай рекомендации по улучшению"
    analysis = await gigachat.generate_response(prompt)
    
    await callback.message.answer_photo(
        buf,
        caption=f"🍽 Анализ питания:\n\n{analysis}"
    )

@router.callback_query(F.data == "stats_predictions")
async def process_predictions(callback: CallbackQuery):
    """Прогнозы достижения целей"""
    user_id = callback.from_user.id
    
    # Получаем все данные пользователя
    user_data = await db.get_full_user_data(user_id)
    
    # Генерируем прогнозы через GigaChat
    prompt = (
        f"На основе данных пользователя сделай прогноз достижения целей:\n"
        f"Текущие показатели: {user_data['current_stats']}\n"
        f"Цели: {user_data['goals']}\n"
        f"История тренировок: {user_data['workout_history']}"
    )
    
    predictions = await gigachat.generate_response(prompt)
    
    await callback.message.answer(
        f"🎯 Прогноз достижения целей:\n\n{predictions}"
    )

@router.callback_query(F.data == "stats_goals")
async def process_goals_progress(callback: CallbackQuery):
    """Прогресс в достижении целей"""
    user_id = callback.from_user.id
    goals = await db.get_user_goals(user_id)
    
    if not goals:
        await callback.message.answer(
            "У вас пока не установлены цели.\n"
            "Используйте /set_goals чтобы установить цели"
        )
        return
    
    goals_text = "🎯 Прогресс целей:\n\n"
    
    for goal in goals:
        progress = (goal['current_value'] / goal['target_value']) * 100
        progress_bar = "▓" * int(progress/10) + "░" * (10 - int(progress/10))
        
        goals_text += (
            f"{goal['title']}\n"
            f"{progress_bar} {progress:.1f}%\n"
            f"Текущий результат: {goal['current_value']}\n"
            f"Цель: {goal['target_value']}\n\n"
        )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Изменить цели", callback_data="edit_goals")],
        [InlineKeyboardButton(text="✨ Получить рекомендации", callback_data="goal_recommendations")]
    ])
    
    await callback.message.answer(goals_text, reply_markup=keyboard) 
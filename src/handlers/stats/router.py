from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from src.database.db import db
import matplotlib.pyplot as plt
from io import BytesIO
import pandas as pd

router = Router()

@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Показать статистику пользователя"""
    user_id = message.from_user.id
    
    # Получаем данные о тренировках
    workouts = await db.get_user_workouts(user_id)
    if not workouts:
        await message.answer("У вас пока нет данных о тренировках")
        return
    
    # Создаем DataFrame для анализа
    df = pd.DataFrame(workouts)
    
    # График прогресса
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 12))
    
    # График количества тренировок по дням
    df['date'].value_counts().sort_index().plot(ax=ax1)
    ax1.set_title('Количество тренировок по дням')
    
    # График прогресса в весах
    df.groupby('exercise')['weight'].mean().plot(kind='bar', ax=ax2)
    ax2.set_title('Средний вес по упражнениям')
    
    # Сохраняем график в буфер
    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    
    # Отправляем график
    await message.answer_photo(buf, caption="Ваша статистика тренировок")
    
    # Текстовая статистика
    stats = {
        'total_workouts': len(workouts),
        'total_exercises': df['exercise'].nunique(),
        'avg_duration': df['duration'].mean(),
        'max_weight': df['weight'].max()
    }
    
    stats_text = (
        f"📊 Общая статистика:\n"
        f"Всего тренировок: {stats['total_workouts']}\n"
        f"Уникальных упражнений: {stats['total_exercises']}\n"
        f"Средняя продолжительность: {stats['avg_duration']:.1f} минут\n"
        f"Максимальный вес: {stats['max_weight']} кг"
    )
    
    await message.answer(stats_text)

@router.message(Command("progress"))
async def cmd_progress(message: Message):
    """Показать прогресс в конкретном упражнении"""
    user_id = message.from_user.id
    
    # Получаем историю упражнений
    exercise_history = await db.get_exercise_history(user_id)
    if not exercise_history:
        await message.answer("У вас пока нет данных о прогрессе в упражнениях")
        return
    
    # Анализируем прогресс
    df = pd.DataFrame(exercise_history)
    
    # График прогресса для каждого упражнения
    for exercise in df['exercise'].unique():
        exercise_data = df[df['exercise'] == exercise]
        
        plt.figure(figsize=(10, 6))
        plt.plot(exercise_data['date'], exercise_data['weight'])
        plt.title(f'Прогресс в {exercise}')
        plt.xlabel('Дата')
        plt.ylabel('Вес (кг)')
        
        # Сохраняем график
        buf = BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        
        # Отправляем график
        await message.answer_photo(buf, caption=f"Прогресс в упражнении {exercise}")
        plt.close() 
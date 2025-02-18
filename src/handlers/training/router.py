from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from src.services.video.analyzer import VideoAnalyzer
from src.services.ai.gigachat import GigaChatService
from src.database.db import db

router = Router()
video_analyzer = VideoAnalyzer()
gigachat = GigaChatService()

@router.message(Command("analyze_technique"))
async def cmd_analyze_technique(message: Message):
    """Анализ техники выполнения упражнения"""
    await message.answer("Отправьте видео вашего упражнения. Поддерживаются: приседания, становая тяга, жим лежа")

@router.message(F.video)
async def process_exercise_video(message: Message):
    """Обработка видео упражнения"""
    user_id = message.from_user.id
    video = message.video
    
    # Скачиваем видео
    video_file = await message.bot.download_file_by_id(video.file_id)
    video_path = f"temp/video_{user_id}_{video.file_id}.mp4"
    
    with open(video_path, "wb") as f:
        f.write(video_file.read())
    
    # Анализируем технику
    analysis_result = await video_analyzer.analyze_exercise(video_path)
    
    # Получаем рекомендации через GigaChat
    prompt = f"На основе анализа техники: {analysis_result}, дай рекомендации по улучшению техники выполнения упражнения"
    recommendations = await gigachat.generate_response(prompt)
    
    # Сохраняем результаты анализа
    await db.save_technique_analysis(user_id, video_path, analysis_result, recommendations)
    
    # Отправляем результаты пользователю
    await message.answer(
        f"Анализ техники выполнения:\n\n"
        f"{analysis_result}\n\n"
        f"Рекомендации:\n{recommendations}"
    )

@router.message(Command("training_plan"))
async def cmd_training_plan(message: Message):
    """Создание плана тренировок"""
    await message.answer("Ответьте на несколько вопросов для составления плана тренировок:")
    await message.answer("1. Ваш уровень подготовки (новичок/средний/продвинутый)?")
    await db.set_user_state(message.from_user.id, "waiting_level")

@router.message(F.text & (lambda msg: db.get_user_state(msg.from_user.id) == "waiting_level"))
async def process_training_level(message: Message):
    """Обработка уровня подготовки"""
    user_id = message.from_user.id
    level = message.text.lower()
    
    await db.update_user_training_level(user_id, level)
    await message.answer("2. Сколько тренировок в неделю вы планируете?")
    await db.set_user_state(user_id, "waiting_frequency")

@router.message(F.text & (lambda msg: db.get_user_state(msg.from_user.id) == "waiting_frequency"))
async def process_training_frequency(message: Message):
    """Обработка частоты тренировок"""
    user_id = message.from_user.id
    frequency = message.text
    
    # Получаем уровень подготовки из БД
    level = await db.get_user_training_level(user_id)
    
    # Генерируем план тренировок через GigaChat
    prompt = f"Создай план тренировок для {level} уровня, {frequency} тренировок в неделю"
    training_plan = await gigachat.generate_response(prompt)
    
    # Сохраняем план
    await db.save_training_plan(user_id, training_plan)
    
    # Отправляем план пользователю
    await message.answer(f"Ваш план тренировок:\n\n{training_plan}")
    
    # Сбрасываем состояние
    await db.clear_user_state(user_id) 
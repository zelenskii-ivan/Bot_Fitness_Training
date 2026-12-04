from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from src.services.video.analyzer import VideoAnalyzer
from src.services.ai.gigachat import GigaChatService
from src.database.db import db

router = Router()
video_analyzer = VideoAnalyzer()
gigachat = GigaChatService()

@router.message(Command("training_plan"))
async def cmd_training_plan(message: Message):
    """Создание плана тренировок"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Набор мышечной массы", callback_data="train_muscle")],
        [InlineKeyboardButton(text="Похудение", callback_data="train_weight_loss")],
        [InlineKeyboardButton(text="Сила и выносливость", callback_data="train_strength")],
        [InlineKeyboardButton(text="Общая физическая подготовка", callback_data="train_general")]
    ])
    
    await message.answer(
        "🏋️‍♂️ Выберите цель тренировок:",
        reply_markup=keyboard
    )

@router.callback_query(F.data.startswith("train_"))
async def process_training_goal(callback: CallbackQuery):
    """Обработка выбора цели тренировок"""
    user_id = callback.from_user.id
    goal = callback.data.split("_")[1]
    
    # Сохраняем цель
    await db.update_user_training_goal(user_id, goal)
    
    await callback.message.answer(
        "Для составления плана тренировок, укажите:\n"
        "1. Ваш уровень подготовки (новичок/средний/продвинутый)\n"
        "2. Сколько раз в неделю готовы тренироваться?\n"
        "3. Есть ли травмы или ограничения?\n"
        "4. Предпочитаемый тип тренировок (дом/зал)\n\n"
        "Отправьте информацию одним сообщением"
    )
    
    await db.set_user_state(user_id, "waiting_training_info")

@router.message(Command("analyze_technique"))
async def cmd_analyze_technique(message: Message):
    """Анализ техники упражнения"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Приседания", callback_data="exercise_squat")],
        [InlineKeyboardButton(text="Становая тяга", callback_data="exercise_deadlift")],
        [InlineKeyboardButton(text="Жим лежа", callback_data="exercise_bench")],
        [InlineKeyboardButton(text="Другое", callback_data="exercise_other")]
    ])
    
    await message.answer(
        "🎥 Выберите упражнение для анализа техники:",
        reply_markup=keyboard
    )

@router.callback_query(F.data.startswith("exercise_"))
async def process_exercise_choice(callback: CallbackQuery):
    """Обработка выбора упражнения"""
    user_id = callback.from_user.id
    exercise = callback.data.split("_")[1]
    
    await db.set_user_state(user_id, f"analyzing_{exercise}")
    
    await callback.message.answer(
        "📹 Отправьте видео выполнения упражнения.\n"
        "Рекомендации для съемки:\n"
        "1. Снимайте сбоку для лучшего анализа\n"
        "2. Убедитесь, что видно все тело\n"
        "3. Хорошее освещение\n"
        "4. Выполните 2-3 повторения"
    )

@router.message(F.video & (lambda msg: db.get_user_state(msg.from_user.id).startswith("analyzing_")))
async def process_technique_video(message: Message):
    """Обработка видео техники"""
    user_id = message.from_user.id
    state = await db.get_user_state(user_id)
    exercise = state.split("_")[1]
    
    # Скачиваем видео
    video = message.video
    video_file = await message.bot.download_file_by_id(video.file_id)
    video_path = f"media/videos/technique_{user_id}_{exercise}.mp4"
    
    with open(video_path, "wb") as f:
        f.write(video_file.read())
    
    # Анализируем технику (передаём тип упражнения: squat/deadlift/bench)
    analysis_result = await video_analyzer.analyze_exercise(video_path, exercise)
    
    # Получаем рекомендации через GigaChat
    prompt = (
        f"На основе анализа техники {exercise}:\n"
        f"{analysis_result}\n"
        f"Дай подробные рекомендации по улучшению техники"
    )
    recommendations = await gigachat.generate_response(prompt)
    
    # Сохраняем результаты анализа
    await db.save_technique_analysis(
        user_id=user_id,
        exercise=exercise,
        video_path=video_path,
        analysis=analysis_result,
        recommendations=recommendations
    )
    
    # Отправляем результаты пользователю
    await message.answer(
        f"🎯 Анализ техники {exercise}:\n\n"
        f"{analysis_result}\n\n"
        f"📝 Рекомендации:\n"
        f"{recommendations}\n\n"
        f"Используйте /progress для отслеживания улучшений"
    )
    
    # Сбрасываем состояние
    await db.clear_user_state(user_id)

@router.message(Command("track_workout"))
async def cmd_track_workout(message: Message):
    """Запись тренировки"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Силовая", callback_data="workout_strength")],
        [InlineKeyboardButton(text="Кардио", callback_data="workout_cardio")],
        [InlineKeyboardButton(text="Растяжка", callback_data="workout_stretch")],
        [InlineKeyboardButton(text="Другое", callback_data="workout_other")]
    ])
    
    await message.answer(
        "💪 Выберите тип тренировки:",
        reply_markup=keyboard
    )

@router.callback_query(F.data.startswith("workout_"))
async def process_workout_type(callback: CallbackQuery):
    """Обработка выбора типа тренировки"""
    user_id = callback.from_user.id
    workout_type = callback.data.split("_")[1]
    
    await db.set_user_state(user_id, f"tracking_workout_{workout_type}")
    
    await callback.message.answer(
        "Опишите вашу тренировку:\n"
        "1. Выполненные упражнения\n"
        "2. Количество подходов и повторений\n"
        "3. Вес снарядов\n"
        "4. Длительность тренировки\n\n"
        "Пример: Приседания 4x12 60кг, Жим 3x10 50кг, 45 минут"
    ) 
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from src.services.ai.gigachat import GigaChatService
from src.services.nutrition.meal_planner import meal_planner
from src.database.db import db

router = Router()
gigachat = GigaChatService()

@router.message(Command("meal_plan"))
async def cmd_meal_plan(message: Message):
    """Создание плана питания"""
    user_id = message.from_user.id
    await message.answer("Пожалуйста, укажите ваши предпочтения в питании (например: вегетарианец, аллергии, и т.д.)")
    # Устанавливаем состояние ожидания предпочтений
    await db.set_user_state(user_id, "waiting_preferences")

@router.message(F.text & (lambda msg: db.get_user_state(msg.from_user.id) == "waiting_preferences"))
async def process_preferences(message: Message):
    """Обработка предпочтений пользователя"""
    user_id = message.from_user.id
    preferences = message.text
    
    # Сохраняем предпочтения
    await db.update_user_preferences(user_id, preferences)
    
    # Генерируем план питания через GigaChat
    prompt = f"Создай план питания на неделю с учетом следующих предпочтений: {preferences}"
    meal_plan = await gigachat.generate_response(prompt)
    
    # Сохраняем и отправляем план
    await db.save_meal_plan(user_id, meal_plan)
    await message.answer(f"Ваш план питания на неделю:\n\n{meal_plan}")
    
    # Сбрасываем состояние
    await db.clear_user_state(user_id)

@router.message(Command("track_meal"))
async def cmd_track_meal(message: Message):
    """Отслеживание приема пищи"""
    await message.answer("Отправьте фото вашего приема пищи с описанием")

@router.message(F.photo)
async def process_meal_photo(message: Message):
    """Обработка фото еды"""
    user_id = message.from_user.id
    photo = message.photo[-1]
    description = message.caption or "Без описания"
    
    # Сохраняем информацию о приеме пищи
    photo_file = await photo.download()
    await db.save_meal_track(user_id, photo_file.name, description)
    
    # Анализируем состав через GigaChat
    analysis = await gigachat.analyze_food_photo(photo_file.name)
    await message.answer(f"Анализ приема пищи:\n{analysis}") 
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from src.services.ai.gigachat import GigaChatService
from src.database.db import db
import json

router = Router()
gigachat = GigaChatService()

@router.message(Command("meal_plan"))
async def cmd_meal_plan(message: Message):
    """Создание плана питания"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Набор массы", callback_data="diet_bulk")],
        [InlineKeyboardButton(text="Похудение", callback_data="diet_cut")],
        [InlineKeyboardButton(text="Поддержание формы", callback_data="diet_maintain")],
        [InlineKeyboardButton(text="Особые требования", callback_data="diet_special")]
    ])
    
    await message.answer(
        "🍽 Выберите цель вашего плана питания:",
        reply_markup=keyboard
    )

@router.callback_query(F.data.startswith("diet_"))
async def process_diet_goal(callback: CallbackQuery):
    """Обработка выбора цели питания"""
    user_id = callback.from_user.id
    goal = callback.data.split("_")[1]
    
    # Сохраняем цель в базу данных
    await db.update_user_diet_goal(user_id, goal)
    
    # Запрашиваем дополнительную информацию
    await callback.message.answer(
        "Пожалуйста, укажите:\n"
        "1. Ваш вес (кг)\n"
        "2. Рост (см)\n"
        "3. Возраст\n"
        "4. Уровень активности (низкий/средний/высокий)\n"
        "5. Аллергии или непереносимость продуктов\n\n"
        "Отправьте информацию одним сообщением"
    )
    
    # Устанавливаем состояние ожидания информации
    await db.set_user_state(user_id, "waiting_diet_info")

@router.message(F.text & (lambda msg: db.get_user_state(msg.from_user.id) == "waiting_diet_info"))
async def process_diet_info(message: Message):
    """Обработка информации для плана питания"""
    user_id = message.from_user.id
    info = message.text
    
    # Получаем цель из базы данных
    goal = await db.get_user_diet_goal(user_id)
    
    # Формируем запрос к GigaChat для создания плана
    prompt = (
        f"Создай персонализированный план питания на неделю.\n"
        f"Цель: {goal}\n"
        f"Информация о пользователе: {info}\n"
        f"План должен включать:\n"
        f"1. Завтрак, обед, ужин и перекуски\n"
        f"2. Калории и макронутриенты\n"
        f"3. Список продуктов для покупки\n"
        f"4. Рекомендации по приготовлению"
    )
    
    # Генерируем план питания
    meal_plan = await gigachat.generate_response(prompt)
    
    # Сохраняем план в базу данных
    await db.save_meal_plan(user_id, meal_plan)
    
    # Отправляем план пользователю
    await message.answer(
        f"🍳 Ваш план питания на неделю:\n\n{meal_plan}\n\n"
        f"Используйте /track_meal для отслеживания приемов пищи"
    )
    
    # Сбрасываем состояние
    await db.clear_user_state(user_id)

@router.message(Command("track_meal"))
async def cmd_track_meal(message: Message):
    """Отслеживание приема пищи"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Завтрак", callback_data="meal_breakfast")],
        [InlineKeyboardButton(text="Обед", callback_data="meal_lunch")],
        [InlineKeyboardButton(text="Ужин", callback_data="meal_dinner")],
        [InlineKeyboardButton(text="Перекус", callback_data="meal_snack")]
    ])
    
    await message.answer(
        "🍽 Выберите прием пищи:",
        reply_markup=keyboard
    )

@router.callback_query(F.data.startswith("meal_"))
async def process_meal_type(callback: CallbackQuery):
    """Обработка выбора типа приема пищи"""
    user_id = callback.from_user.id
    meal_type = callback.data.split("_")[1]
    
    # Сохраняем тип приема пищи
    await db.set_user_state(user_id, f"tracking_meal_{meal_type}")
    
    await callback.message.answer(
        "Отправьте фото вашего приема пищи и описание блюд.\n"
        "Например: Овсянка с бананом и медом, 300г"
    )

@router.message(F.photo & (lambda msg: db.get_user_state(msg.from_user.id).startswith("tracking_meal_")))
async def process_meal_photo(message: Message):
    """Обработка фото приема пищи"""
    user_id = message.from_user.id
    state = await db.get_user_state(user_id)
    meal_type = state.split("_")[2]
    
    # Сохраняем фото
    photo = message.photo[-1]
    photo_file = await photo.download()
    description = message.caption or "Без описания"
    
    # Анализируем состав и калории через GigaChat
    prompt = f"Проанализируй состав и калорийность блюда по описанию: {description}"
    analysis = await gigachat.generate_response(prompt)
    
    # Сохраняем информацию в базу данных
    await db.save_meal_track(
        user_id=user_id,
        meal_type=meal_type,
        photo_path=photo_file.name,
        description=description,
        analysis=analysis
    )
    
    # Отправляем анализ пользователю
    await message.answer(
        f"✅ Прием пищи записан!\n\n"
        f"Анализ блюда:\n{analysis}\n\n"
        f"Используйте /stats для просмотра статистики питания"
    )
    
    # Сбрасываем состояние
    await db.clear_user_state(user_id) 
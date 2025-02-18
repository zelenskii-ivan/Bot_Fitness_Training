from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from src.database.db import db
from src.services.ai.gigachat import GigaChatService

router = Router(name='premium')
logger = logging.getLogger(__name__)
gigachat = GigaChatService()

@router.message(F.text == "💎 Премиум")
async def show_premium(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="🏋️‍♂️ Индивидуальные тренировки", callback_data="individual_program")
        builder.button(text="🥗 Персональное питание", callback_data="individual_diet")
        builder.button(text="💊 Фармакология", callback_data="pharma_info")
        builder.button(text="💳 Купить премиум", callback_data="buy_premium")
        builder.adjust(1)
        
        await message.answer(
            "💎 Премиум-возможности:\n\n"
            "• Индивидуальные программы тренировок\n"
            "• Персональные планы питания\n"
            "• Консультации специалистов\n"
            "• Раздел фармакологии\n"
            "• Расширенная статистика\n\n"
            "Стоимость: 999₽/месяц\n\n"
            "Выберите интересующий раздел:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_premium: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")

@router.callback_query(F.data == "buy_premium")
async def buy_premium(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="💳 Оплата картой", callback_data="pay_card_premium")
        builder.button(text="💰 Криптовалютой", callback_data="pay_crypto_premium")
        builder.button(text="🔙 Назад", callback_data="back_to_premium")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "💎 Оформление премиум-подписки\n\n"
            "Стоимость: 999₽/месяц\n\n"
            "Что входит:\n"
            "• Индивидуальные программы\n"
            "• Персональное питание\n"
            "• Консультации экспертов\n"
            "• Фармакология\n"
            "• Расширенная статистика\n\n"
            "Выберите способ оплаты:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in buy_premium: {e}")

@router.callback_query(F.data == "get_premium")
async def get_premium(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="💳 Оплата картой", callback_data="pay_card_premium")
        builder.button(text="💰 Криптовалютой", callback_data="pay_crypto_premium")
        builder.button(text="🔙 Назад", callback_data="back_to_premium")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "💎 Получить премиум-доступ\n\n"
            "Стоимость: 999₽/месяц\n\n"
            "После оплаты вы получите:\n"
            "• Индивидуальные программы\n"
            "• Персональное питание\n"
            "• Консультации экспертов\n"
            "• Фармакология\n"
            "• Расширенная статистика\n\n"
            "Выберите способ оплаты:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in get_premium: {e}")

@router.callback_query(F.data == "back_to_premium")
async def back_to_premium(callback: types.CallbackQuery):
    await show_premium(callback.message)

@router.callback_query(F.data.startswith("pay_"))
async def process_payment(callback: types.CallbackQuery):
    try:
        payment_type = callback.data.replace("pay_", "").replace("_premium", "")
        builder = InlineKeyboardBuilder()
        builder.button(text="✅ Подтвердить", callback_data=f"confirm_premium_{payment_type}")
        builder.button(text="🔙 Назад", callback_data="buy_premium")
        builder.adjust(1)
        
        if payment_type == "card":
            await callback.message.edit_text(
                "💳 Оплата премиум-подписки\n\n"
                "Стоимость: 999₽/месяц\n\n"
                "Для оплаты используйте:\n"
                "1. СБП по номеру +7989-289-47-77\n"
                "2. Перевод на карту: 2200 7013 8628 2732\n\n"
                "После оплаты нажмите 'Подтвердить'",
                reply_markup=builder.as_markup()
            )
        elif payment_type == "crypto":
            await callback.message.edit_text(
                "💰 Оплата премиум-подписки\n\n"
                "Стоимость: 999₽/месяц\n\n"
                "Для оплаты используйте:\n"
                "1. СБП по номеру +7989-289-47-77\n"
                "2. Перевод на карту: 2200 7013 8628 2732\n"
                "3. Криптовалюта\n"
                "BTC: bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh\n"
                "ETH: 0x71C7656EC7ab88b098defB751B7401B5f6d8976F\n"
                "USDT (TRC20): TPg3gVeaKQf5FyY5rWkjwgqgnH3xqusZNK\n\n"
                "После оплаты нажмите 'Подтвердить'",
                reply_markup=builder.as_markup()
            )
    except Exception as e:
        logger.error(f"Error in process_payment: {e}")
        await callback.message.edit_text(
            "❌ Произошла ошибка. Попробуйте позже.",
            reply_markup=InlineKeyboardBuilder().button(
                text="🔙 Назад", callback_data="buy_premium"
            ).as_markup()
        )

async def check_premium(user_id: int, feature: str) -> bool:
    """Проверяет доступ к премиум-функции"""
    # Здесь должна быть проверка в базе данных
    return False  # Пока всегда возвращаем False 

@router.message(Command("premium_analyze"))
async def premium_analyze(message: Message):
    """Расширенный анализ техники с ИИ"""
    user_id = message.from_user.id
    
    # Проверяем премиум статус
    if not await db.is_premium_user(user_id):
        await message.answer(
            "⭐️ Эта функция доступна только премиум пользователям.\n"
            "Используйте /premium для получения информации о подписке."
        )
        return
    
    await message.answer(
        "🎯 Отправьте видео вашего упражнения для расширенного анализа.\n"
        "Я проанализирую:\n"
        "- Технику выполнения\n"
        "- Скорость движения\n"
        "- Положение суставов\n"
        "- Баланс и стабильность"
    )

@router.message(Command("premium_meal"))
async def premium_meal(message: Message):
    """Расширенное планирование питания"""
    user_id = message.from_user.id
    
    if not await db.is_premium_user(user_id):
        await message.answer(
            "⭐️ Эта функция доступна только премиум пользователям.\n"
            "Используйте /premium для получения информации о подписке."
        )
        return
    
    # Создаем клавиатуру для выбора опций
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Персональный план от диетолога", callback_data="diet_personal")],
        [InlineKeyboardButton(text="Доставка здоровой еды", callback_data="food_delivery")],
        [InlineKeyboardButton(text="Анализ рациона с ИИ", callback_data="diet_ai")]
    ])
    
    await message.answer(
        "🍽 Выберите премиум опцию:",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "diet_ai")
async def process_diet_ai(callback: CallbackQuery):
    """Анализ рациона с помощью ИИ"""
    user_id = callback.from_user.id
    
    # Получаем историю питания пользователя
    meals = await db.get_user_meals(user_id)
    
    # Формируем запрос к GigaChat
    prompt = f"Проанализируй рацион питания и дай рекомендации по улучшению: {meals}"
    analysis = await gigachat.generate_response(prompt)
    
    await callback.message.answer(analysis)

@router.callback_query(F.data == "diet_personal")
async def process_diet_personal(callback: CallbackQuery):
    """Запрос на персональный план от диетолога"""
    await callback.message.answer(
        "👩‍⚕️ Заявка на консультацию диетолога принята!\n"
        "Наш специалист свяжется с вами в течение 24 часов.\n"
        "Пожалуйста, заполните анкету: /diet_questionnaire"
    )

@router.callback_query(F.data == "food_delivery")
async def process_food_delivery(callback: CallbackQuery):
    """Интеграция с сервисом доставки еды"""
    # Здесь будет интеграция с сервисом доставки
    await callback.message.answer(
        "🚚 Доставка здоровой еды:\n\n"
        "1. Performance Food\n"
        "2. Grow Food\n"
        "3. Level Kitchen\n\n"
        "Выберите сервис для подключения: /connect_delivery"
    )

@router.message(Command("premium_stats"))
async def premium_stats(message: Message):
    """Расширенная статистика для премиум пользователей"""
    user_id = message.from_user.id
    
    if not await db.is_premium_user(user_id):
        await message.answer(
            "⭐️ Эта функция доступна только премиум пользователям.\n"
            "Используйте /premium для получения информации о подписке."
        )
        return
    
    # Получаем расширенную статистику
    stats = await db.get_premium_stats(user_id)
    
    # Генерируем прогноз с помощью ИИ
    prompt = f"На основе статистики тренировок, сделай прогноз результатов на месяц вперед: {stats}"
    forecast = await gigachat.generate_response(prompt)
    
    await message.answer(
        f"📊 Ваша расширенная статистика:\n\n"
        f"{stats}\n\n"
        f"🎯 Прогноз на следующий месяц:\n"
        f"{forecast}"
    ) 
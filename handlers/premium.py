from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging

router = Router(name='premium')
logger = logging.getLogger(__name__)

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
from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import DONATION_OPTIONS  # Импортируем настройки донатов
import logging

router = Router(name='donations')
logger = logging.getLogger(__name__)

@router.message(Command("donate"))
async def donate_command(message: types.Message):
    builder = InlineKeyboardBuilder()
    for option_id, option in DONATION_OPTIONS.items():
        builder.button(
            text=f"{option['description']} - {option['amount']}₽",
            callback_data=f"donate_{option_id}"
        )
    builder.button(text="💎 Своя сумма", callback_data="donate_custom")
    builder.adjust(1)
    
    await message.reply(
        "💖 Поддержка проекта:\n\n"
        "Выберите сумму поддержки или укажите свою:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("donate_"))
async def process_donation(callback: types.CallbackQuery):
    try:
        option_id = callback.data.split("_")[1]
        if option_id == "custom":
            await callback.message.edit_text(
                "💎 Введите желаемую сумму поддержки в рублях:"
            )
            return
        
        # Проверяем, что опция существует
        if option_id not in DONATION_OPTIONS:
            await callback.message.edit_text("❌ Ошибка: неверная опция")
            return
            
        option = DONATION_OPTIONS[option_id]
        builder = InlineKeyboardBuilder()
        builder.button(text="✅ Подтвердить", callback_data=f"confirm_donate_{option_id}")
        builder.button(text="🔙 Назад", callback_data="back_to_donate")
        builder.adjust(1)
        
        await callback.message.edit_text(
            f"💖 Спасибо за выбор опции {option['description']}!\n\n"
            f"Для оплаты {option['amount']}₽, используйте:\n"
            "1. СБП по номеру +7989-289-47-77\n"
            "2. Перевод на карту: 2200 7013 8628 2732\n\n"
            "После оплаты нажмите 'Подтвердить'",
            reply_markup=builder.as_markup()
        )
        
        # Логируем для отладки
        logger.info(f"Processing donation: option_id={option_id}, amount={option['amount']}")
        
    except Exception as e:
        logger.error(f"Error in process_donation: {e}")
        await callback.message.edit_text("❌ Произошла ошибка. Попробуйте позже.")

@router.message(F.text == "💖 Поддержать")
async def show_donation_options(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 Банковская карта", callback_data="payment_card")
    builder.button(text="🥝 QIWI", url="https://qiwi.com/n/ZELENSKIIIVAN")
    builder.button(text="💰 Криптовалюта", callback_data="payment_crypto")
    builder.button(text="🤝 Партнерство", callback_data="payment_partnership")
    builder.adjust(1)
    
    await message.answer(
        "💖 Поддержка проекта\n\n"
        "Выберите удобный способ поддержки:\n\n"
        "• Разовый платеж\n"
        "• Ежемесячная подписка\n"
        "• Партнерское сотрудничество\n\n"
        "Ваша поддержка помогает развивать проект!",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "payment_card")
async def show_card_details(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="🤝 Партнерство", callback_data="payment_partnership")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "💳 Способы оплаты:\n\n"
        "1️⃣ СБП по номеру:\n"
        "+7-989-289-4777\n\n"
        "2️⃣ Банковская карта:\n"
        "2200 7013 8628 2732\n"
        "Получатель: Иван Зеленский\n\n"
        "После перевода отправьте скриншот чека в поддержку @nextstep_support",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "payment_crypto")
async def show_crypto_details(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="🤝 Партнерство", callback_data="payment_partnership")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "💰 Криптовалюта\n\n"
        "BTC: bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh\n"
        "ETH: 0x71C7656EC7ab88b098defB751B7401B5f6d8976F\n"
        "USDT (TRC20): TPg3gVeaKQf5FyY5rWkjwgqgnH3xqusZNK\n\n"
        "После перевода отправьте TX ID в поддержку @nextstep_support",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "payment_partnership")
async def show_partnership(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 Банковская карта", callback_data="payment_card")
    builder.button(text="🥝 QIWI", url="https://qiwi.com/n/ZELENSKIIIVAN")
    builder.button(text="💰 Криптовалюта", callback_data="payment_crypto")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "🤝 Партнерство\n\n"
        "Мы открыты к сотрудничеству с:\n"
        "• Фитнес-брендами\n"
        "• Производителями спортивного питания\n"
        "• Спортивными клубами\n\n"
        "Для обсуждения условий напишите: @Zelenskii_ivan",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "back_to_donate")
async def back_to_donate(callback: types.CallbackQuery):
    await show_donation_options(callback.message)

def register_handlers(dp):
    dp.include_router(router) 
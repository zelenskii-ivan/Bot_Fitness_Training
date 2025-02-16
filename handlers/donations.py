from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

DONATION_OPTIONS = {
    'small': {'amount': 100, 'description': '☕ На кофе'},
    'medium': {'amount': 300, 'description': '🏋️‍♂️ Поддержка'},
    'large': {'amount': 500, 'description': '🚀 Премиум'}
}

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
    option_id = callback.data.split("_")[1]
    if option_id == "custom":
        await callback.message.edit_text(
            "💎 Введите желаемую сумму поддержки в рублях:"
        )
        return
    
    option = DONATION_OPTIONS[option_id]
    await callback.message.edit_text(
        f"💖 Спасибо за выбор опции {option['description']}!\n\n"
        f"Для оплаты {option['amount']}₽, используйте:\n"
        "1. СБП по номеру +7989-289-47-77\n"
        "2. Перевод на карту: 2200 7013 8628 2732\n\n"
        "После оплаты нажмите 'Подтвердить'",
        reply_markup=InlineKeyboardBuilder().button(
            text="✅ Подтвердить",
            callback_data=f"confirm_donate_{option_id}"
        ).as_markup()
    )

def register_handlers(dp):
    dp.include_router(router) 
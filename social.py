from aiogram import Router, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

@router.message(Command("social"))
async def social_command(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="📱 Telegram", url="https://t.me/Zelenskii_ivan")
    builder.button(text="📸 Instagram", url="https://instagram.com/zelenskii_ivan")
    builder.button(text="💬 Чат поддержки", url="https://t.me/nextstep_support")
    builder.adjust(1)
    
    await message.answer(
        "🌐 Социальные сети и контакты:\n\n"
        "• Следите за обновлениями\n"
        "• Задавайте вопросы\n"
        "• Делитесь успехами",
        reply_markup=builder.as_markup()
    ) 
from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging

router = Router(name='social')
logger = logging.getLogger(__name__)

@router.message(F.text == "👥 Социальные сети")
async def show_social(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="📱 Telegram канал", url="https://t.me/Zelenskii_ivan")
    builder.button(text="📸 Instagram", url="https://instagram.com/zelenskii_ivan")
    builder.button(text="💬 Чат поддержки", url="https://t.me/nextstep_support")
    builder.adjust(1)
    
    await message.answer(
        "🌐 Наши социальные сети:\n\n"
        "• Следите за обновлениями\n"
        "• Задавайте вопросы\n"
        "• Делитесь успехами",
        reply_markup=builder.as_markup()
    ) 
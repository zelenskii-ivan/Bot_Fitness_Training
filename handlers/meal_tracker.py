from aiogram import Router, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

@router.message(Command("nutrition"))
async def nutrition_command(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="🍳 Добавить приём пищи", callback_data="add_meal")
    builder.button(text="📊 Статистика питания", callback_data="meal_stats")
    builder.button(text="📝 Дневник питания", callback_data="meal_diary")
    builder.adjust(1)
    
    await message.answer(
        "🍽 Трекер питания\n\n"
        "• Записывайте приёмы пищи\n"
        "• Отслеживайте калории\n"
        "• Анализируйте привычки",
        reply_markup=builder.as_markup()
    )

@router.callback_query(lambda c: c.data == "add_meal")
async def process_add_meal(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="🍳 Завтрак", callback_data="meal_breakfast")
    builder.button(text="🥗 Обед", callback_data="meal_lunch")
    builder.button(text="🍖 Ужин", callback_data="meal_dinner")
    builder.button(text="🥪 Перекус", callback_data="meal_snack")
    builder.adjust(2)
    
    await callback.message.edit_text(
        "Выберите приём пищи:",
        reply_markup=builder.as_markup()
    )

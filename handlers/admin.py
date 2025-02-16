from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import ADMIN_ID

router = Router()

@router.message(Command("admin"))
async def admin_command(message: types.Message):
    if str(message.from_user.id) != ADMIN_ID:
        await message.reply("❌ У вас нет доступа к этой команде.")
        return
        
    builder = InlineKeyboardBuilder()
    builder.button(text="✏️ Редактировать программу", callback_data="edit_program")
    builder.button(text="👥 Статистика пользователей", callback_data="users_stats")
    builder.button(text="📢 Рассылка", callback_data="broadcast")
    builder.adjust(1)
    
    await message.reply(
        "👨‍💻 Панель администратора:\n\n"
        "• Редактирование программы\n"
        "• Статистика использования\n"
        "• Управление рассылками",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "edit_program")
async def edit_program(callback: types.CallbackQuery):
    if str(callback.from_user.id) != ADMIN_ID:
        await callback.answer("❌ У вас нет доступа к этой функции.")
        return
        
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Добавить упражнение", callback_data="add_exercise")
    builder.button(text="✏️ Изменить существующее", callback_data="modify_exercise")
    builder.button(text="❌ Удалить упражнение", callback_data="delete_exercise")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "✏️ Редактирование программы:\n\n"
        "Выберите действие:",
        reply_markup=builder.as_markup()
    )

def register_handlers(dp):
    dp.include_router(router) 
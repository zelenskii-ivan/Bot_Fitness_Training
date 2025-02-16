from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime, timedelta

router = Router()

class ReminderStates(StatesGroup):
    waiting_for_time = State()
    waiting_for_days = State()

@router.message(Command("reminders"))
async def reminders_command(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="⏰ Установить напоминание", callback_data="set_reminder")
    builder.button(text="📝 Мои напоминания", callback_data="view_reminders")
    builder.button(text="❌ Удалить напоминания", callback_data="delete_reminders")
    builder.adjust(1)
    
    await message.reply(
        "⏰ Управление напоминаниями:\n\n"
        "• Установите время тренировок\n"
        "• Получайте уведомления\n"
        "• Не пропускайте занятия",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "set_reminder")
async def process_set_reminder(callback: types.CallbackQuery, state: FSMContext):
    builder = InlineKeyboardBuilder()
    times = ["07:00", "09:00", "12:00", "15:00", "18:00", "20:00"]
    
    for time in times:
        builder.button(text=f"⏰ {time}", callback_data=f"reminder_time_{time}")
    builder.button(text="🕐 Другое время", callback_data="custom_time")
    builder.adjust(2)
    
    await state.set_state(ReminderStates.waiting_for_time)
    await callback.message.edit_text(
        "⏰ Выберите время для напоминаний:",
        reply_markup=builder.as_markup()
    )

def register_handlers(dp):
    dp.include_router(router) 
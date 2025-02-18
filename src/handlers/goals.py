from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()

class GoalStates(StatesGroup):
    waiting_for_type = State()
    waiting_for_target = State()
    waiting_for_deadline = State()

@router.message(Command("goals"))
async def goals_command(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="🎯 Поставить цель", callback_data="set_goal")
    builder.button(text="📊 Мои цели", callback_data="view_goals")
    builder.button(text="✅ Достигнутые цели", callback_data="completed_goals")
    builder.adjust(1)
    
    await message.reply(
        "🎯 Управление целями:\n\n"
        "• Ставьте конкретные цели\n"
        "• Отслеживайте прогресс\n"
        "• Получайте награды за достижения",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "set_goal")
async def process_set_goal(callback: types.CallbackQuery, state: FSMContext):
    builder = InlineKeyboardBuilder()
    builder.button(text="💪 Вес в упражнении", callback_data="goal_exercise")
    builder.button(text="⚖️ Вес тела", callback_data="goal_weight")
    builder.button(text="🏋️‍♂️ Объем тренировок", callback_data="goal_volume")
    builder.adjust(1)
    
    await state.set_state(GoalStates.waiting_for_type)
    await callback.message.edit_text(
        "🎯 Выберите тип цели:",
        reply_markup=builder.as_markup()
    )

def register_handlers(dp):
    dp.include_router(router) 
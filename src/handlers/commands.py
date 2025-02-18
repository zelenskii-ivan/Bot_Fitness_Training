from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer("Привет! Бот запущен и работает.")

@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer("Это бот Next Step. Используйте /start для начала работы.")

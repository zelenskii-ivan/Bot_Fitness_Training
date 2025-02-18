import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from src.core.config import BOT_TOKEN, GIGACHAT_API_KEY
from src.handlers import (
    nutrition,
    training,
    social,
    stats,
    premium,
    help
)
from src.database.db import db
from src.services.ai.gigachat import GigaChatService
from src.services.video.analyzer import VideoAnalyzer

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='bot.log'
)
logger = logging.getLogger(__name__)

# Инициализация сервисов
gigachat = GigaChatService()
video_analyzer = VideoAnalyzer()

# Команды бота
async def set_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="help", description="Помощь"),
        BotCommand(command="meal_plan", description="План питания"),
        BotCommand(command="track_meal", description="Записать прием пищи"),
        BotCommand(command="analyze_technique", description="Анализ техники"),
        BotCommand(command="training_plan", description="План тренировок"),
        BotCommand(command="stats", description="Статистика"),
        BotCommand(command="progress", description="Прогресс"),
        BotCommand(command="community", description="Сообщество"),
        BotCommand(command="premium", description="Премиум функции")
    ]
    await bot.set_my_commands(commands)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Регистрация роутеров
dp.include_router(help.router)
dp.include_router(premium.router)
dp.include_router(training.router)
dp.include_router(nutrition.router)
dp.include_router(social.router)
dp.include_router(stats.router)

async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    try:
        # Инициализация базы данных
        await db.connect()
        logger.info("Database connected successfully")
        
        # Установка команд бота
        await set_commands(bot)
        logger.info("Bot commands set successfully")
        
        # Проверка подключения к GigaChat
        test_response = await gigachat.generate_response("Test connection")
        if test_response:
            logger.info("GigaChat connection successful")
        
        # Проверка анализатора видео
        if video_analyzer:
            logger.info("Video analyzer initialized successfully")
        
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise

async def on_shutdown(bot: Bot):
    """Действия при остановке бота"""
    try:
        # Закрытие соединения с базой данных
        if db.conn:
            db.conn.close()
            logger.info("Database connection closed")
        
        # Закрытие сессии бота
        await bot.session.close()
        logger.info("Bot session closed")
        
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")

async def main():
    try:
        # Запуск бота
        logger.info("Starting bot...")
        await on_startup(bot)
        
        # Удаление вебхука на всякий случай
        await bot.delete_webhook(drop_pending_updates=True)
        
        # Запуск поллинга
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
        
    except Exception as e:
        logger.error(f"Critical error: {e}")
        raise
    finally:
        await on_shutdown(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped")

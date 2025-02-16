import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import training, donations, nutrition, social, stats, premium, help

# Настройка логирования
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Регистрация роутеров с логированием
logger.info("Registering routers...")

# Регистрируем роутеры в правильном порядке
dp.include_router(premium.router)  # Премиум первым
logger.info("Premium router registered")

dp.include_router(training.router)
logger.info("Training router registered")

dp.include_router(donations.router)
logger.info("Donations router registered")

dp.include_router(nutrition.router)
logger.info("Nutrition router registered")

dp.include_router(social.router)
logger.info("Social router registered")

dp.include_router(stats.router)
logger.info("Stats router registered")

dp.include_router(help.router)
logger.info("Help router registered")

async def main():
    try:
        logger.info("Bot starting...")
        # Удаляем все обновления, накопившиеся за время отключения бота
        await bot.delete_webhook(drop_pending_updates=True)
        # Запускаем бота
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())

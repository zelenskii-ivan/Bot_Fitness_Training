import asyncio
from src.core.app import NextStepBot

if __name__ == "__main__":
    try:
        # Создаем экземпляр бота
        bot = NextStepBot()
        
        # Запускаем бота
        asyncio.run(bot.start())
    except (KeyboardInterrupt, SystemExit):
        print("Bot stopped") 
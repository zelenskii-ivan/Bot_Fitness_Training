import logging
from datetime import datetime
import psutil
import asyncio
from aiogram import Bot
from database import db

class BotMonitor:
    def __init__(self, bot: Bot, admin_chat_id: int):
        self.bot = bot
        self.admin_chat_id = admin_chat_id
        self.logger = logging.getLogger('BotMonitor')
        self.start_time = datetime.now()

    async def check_system_resources(self):
        """Проверяет системные ресурсы"""
        try:
            cpu_percent = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            
            if cpu_percent > 80 or memory.percent > 80:
                await self.alert_admin(
                    f"⚠️ Высокая нагрузка!\n"
                    f"CPU: {cpu_percent}%\n"
                    f"RAM: {memory.percent}%"
                )
        except Exception as e:
            self.logger.error(f"Ошибка проверки ресурсов: {e}")

    async def get_bot_statistics(self):
        """Собирает статистику бота"""
        try:
            users = len(db.collection('users').get())
            uptime = datetime.now() - self.start_time
            
            stats = (
                f"📊 Статистика бота:\n"
                f"👥 Пользователей: {users}\n"
                f"⏱ Аптайм: {uptime.days}d {uptime.seconds//3600}h"
            )
            
            await self.alert_admin(stats)
        except Exception as e:
            self.logger.error(f"Ошибка статистики: {e}")

    async def alert_admin(self, message: str):
        """Отправляет сообщение администратору"""
        try:
            await self.bot.send_message(self.admin_chat_id, message)
        except Exception as e:
            self.logger.error(f"Ошибка отправки: {e}")

    async def monitor_loop(self):
        """Основной цикл мониторинга"""
        while True:
            try:
                await self.check_system_resources()
                await self.get_bot_statistics()
                await asyncio.sleep(3600)  # Проверка каждый час
            except Exception as e:
                self.logger.error(f"Ошибка мониторинга: {e}")
                await asyncio.sleep(300) 
import os
import aiohttp
from src.core.config import GIGACHAT_API_KEY

class GigaChatService:
    def __init__(self):
        self.api_key = GIGACHAT_API_KEY
        self.base_url = "https://gigachat.api.sbercloud.ru/api/v1"
        
    async def _get_token(self):
        """Получение токена для GigaChat"""
        auth_url = f"{self.base_url}/oauth/token"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(auth_url, headers=headers) as response:
                data = await response.json()
                return data["access_token"]
    
    async def generate_response(self, prompt: str) -> str:
        """Генерация ответа через GigaChat"""
        token = await self._get_token()
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "GigaChat:latest",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/chat/completions", 
                                  headers=headers, 
                                  json=data) as response:
                result = await response.json()
                return result["choices"][0]["message"]["content"]
    
    async def analyze_food_photo(self, photo_path: str) -> str:
        """Анализ фото еды через GigaChat"""
        # Здесь будет код для анализа фото через GigaChat Vision
        # Пока заглушка
        return "Анализ фото еды будет доступен позже" 
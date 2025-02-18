import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

class Database:
    def __init__(self):
        self.db_path = Path("bot_database.db")
        self.conn = None
        self.cursor = None

    async def connect(self):
        """Подключение к базе данных"""
        self.conn = sqlite3.connect(str(self.db_path))
        self.cursor = self.conn.cursor()
        await self.create_tables()

    async def create_tables(self):
        """Создание всех необходимых таблиц"""
        # Таблица пользователей
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                location TEXT,
                preferences TEXT,
                training_level TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_active TIMESTAMP,
                state TEXT
            )
        ''')

        # Таблица тренировок
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date TIMESTAMP,
                duration INTEGER,
                type TEXT,
                notes TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')

        # Таблица упражнений
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exercises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workout_id INTEGER,
                name TEXT,
                sets INTEGER,
                reps INTEGER,
                weight REAL,
                video_path TEXT,
                technique_score REAL,
                recommendations TEXT,
                FOREIGN KEY (workout_id) REFERENCES workouts (id)
            )
        ''')

        # Таблица питания
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS meals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date TIMESTAMP,
                meal_type TEXT,
                description TEXT,
                photo_path TEXT,
                calories INTEGER,
                analysis TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')

        # Таблица достижений
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                title TEXT,
                description TEXT,
                date_earned TIMESTAMP,
                badge_path TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')

        # Таблица социальных связей
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS social_connections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                partner_id INTEGER,
                status TEXT,
                created_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (partner_id) REFERENCES users (user_id)
            )
        ''')

        self.conn.commit()

    # Методы для работы с пользователями
    async def add_user(self, user_id: int, username: str):
        self.cursor.execute(
            'INSERT OR IGNORE INTO users (user_id, username, last_active) VALUES (?, ?, ?)',
            (user_id, username, datetime.now())
        )
        self.conn.commit()

    async def update_user_preferences(self, user_id: int, preferences: str):
        self.cursor.execute(
            'UPDATE users SET preferences = ? WHERE user_id = ?',
            (preferences, user_id)
        )
        self.conn.commit()

    async def get_user_state(self, user_id: int) -> Optional[str]:
        self.cursor.execute('SELECT state FROM users WHERE user_id = ?', (user_id,))
        result = self.cursor.fetchone()
        return result[0] if result else None

    async def set_user_state(self, user_id: int, state: str):
        self.cursor.execute(
            'UPDATE users SET state = ? WHERE user_id = ?',
            (state, user_id)
        )
        self.conn.commit()

    # Методы для работы с тренировками
    async def save_workout(self, user_id: int, workout_data: Dict[str, Any]):
        self.cursor.execute(
            '''INSERT INTO workouts (user_id, date, duration, type, notes)
               VALUES (?, ?, ?, ?, ?)''',
            (user_id, workout_data['date'], workout_data['duration'],
             workout_data['type'], workout_data.get('notes'))
        )
        workout_id = self.cursor.lastrowid
        
        # Сохраняем упражнения
        for exercise in workout_data.get('exercises', []):
            self.cursor.execute(
                '''INSERT INTO exercises (workout_id, name, sets, reps, weight)
                   VALUES (?, ?, ?, ?, ?)''',
                (workout_id, exercise['name'], exercise['sets'],
                 exercise['reps'], exercise['weight'])
            )
        
        self.conn.commit()
        return workout_id

    async def save_technique_analysis(self, user_id: int, video_path: str,
                                    analysis: Dict[str, Any], recommendations: str):
        self.cursor.execute(
            '''UPDATE exercises 
               SET video_path = ?, technique_score = ?, recommendations = ?
               WHERE id = (SELECT id FROM exercises WHERE user_id = ? 
                          ORDER BY id DESC LIMIT 1)''',
            (video_path, analysis.get('score', 0), recommendations, user_id)
        )
        self.conn.commit()

    # Методы для работы с питанием
    async def save_meal_plan(self, user_id: int, meal_plan: str):
        self.cursor.execute(
            'INSERT INTO meals (user_id, date, meal_type, description) VALUES (?, ?, ?, ?)',
            (user_id, datetime.now(), 'plan', meal_plan)
        )
        self.conn.commit()

    async def save_meal_track(self, user_id: int, photo_path: str, description: str):
        self.cursor.execute(
            '''INSERT INTO meals (user_id, date, photo_path, description)
               VALUES (?, ?, ?, ?)''',
            (user_id, datetime.now(), photo_path, description)
        )
        self.conn.commit()

    # Методы для работы с достижениями
    async def add_achievement(self, user_id: int, title: str, description: str):
        self.cursor.execute(
            '''INSERT INTO achievements (user_id, title, description, date_earned)
               VALUES (?, ?, ?, ?)''',
            (user_id, title, description, datetime.now())
        )
        self.conn.commit()

    async def get_user_achievements(self, user_id: int) -> List[Dict[str, Any]]:
        self.cursor.execute(
            'SELECT title, description, date_earned FROM achievements WHERE user_id = ?',
            (user_id,)
        )
        achievements = self.cursor.fetchall()
        return [
            {
                'title': a[0],
                'description': a[1],
                'date_earned': a[2]
            }
            for a in achievements
        ]

    # Методы для социальных функций
    async def find_nearby_partners(self, location: str) -> List[Dict[str, Any]]:
        self.cursor.execute(
            '''SELECT user_id, username, location FROM users 
               WHERE location LIKE ? AND user_id != ?''',
            (f"%{location}%", location)
        )
        partners = self.cursor.fetchall()
        return [
            {
                'user_id': p[0],
                'username': p[1],
                'location': p[2],
                'distance': 0  # В будущем можно добавить расчет расстояния
            }
            for p in partners
        ]

    # Методы для статистики
    async def get_user_progress(self, user_id: int) -> Dict[str, Any]:
        # Получаем статистику тренировок
        self.cursor.execute(
            '''SELECT COUNT(*) as workouts_count,
                      SUM(duration) as total_time
               FROM workouts WHERE user_id = ?''',
            (user_id,)
        )
        workout_stats = self.cursor.fetchone()
        
        # Получаем количество достижений
        self.cursor.execute(
            'SELECT COUNT(*) FROM achievements WHERE user_id = ?',
            (user_id,)
        )
        achievements_count = self.cursor.fetchone()[0]
        
        return {
            'workouts_count': workout_stats[0],
            'total_time': workout_stats[1],
            'achievements_count': achievements_count,
            'current_streak': self._calculate_streak(user_id)
        }

    def _calculate_streak(self, user_id: int) -> int:
        """Вычисление текущей серии тренировок"""
        self.cursor.execute(
            '''SELECT date FROM workouts 
               WHERE user_id = ? 
               ORDER BY date DESC''',
            (user_id,)
        )
        dates = self.cursor.fetchall()
        
        if not dates:
            return 0
            
        streak = 1
        last_date = datetime.strptime(dates[0][0], '%Y-%m-%d %H:%M:%S')
        
        for date_tuple in dates[1:]:
            current_date = datetime.strptime(date_tuple[0], '%Y-%m-%d %H:%M:%S')
            diff = (last_date - current_date).days
            
            if diff == 1:
                streak += 1
                last_date = current_date
            else:
                break
                
        return streak

db = Database()

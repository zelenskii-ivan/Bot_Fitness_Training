from typing import Optional, Dict, List, AsyncGenerator
from sqlalchemy import select, and_
from .models import Base, User, Achievement, WorkoutSession, TechniqueAnalysis
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.engine = create_async_engine(
            'sqlite+aiosqlite:///test_database.db',
            echo=True
        )
        self.SessionLocal = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

    async def init_db(self):
        """Инициализация базы данных"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Получает сессию базы данных"""
        session = self.SessionLocal()
        try:
            yield session
        finally:
            await session.close()

    async def get_technique_analyses(self, user_id: int, exercise_type: str = None) -> List[Dict]:
        """Получает историю анализов техники пользователя"""
        session = self.SessionLocal()
        try:
            query = select(TechniqueAnalysis).where(TechniqueAnalysis.user_id == user_id)
            if exercise_type:
                query = query.where(TechniqueAnalysis.exercise_type == exercise_type)
            result = await session.execute(query)
            analyses = result.scalars().all()
            return [
                {
                    "id": a.id,
                    "exercise_type": a.exercise_type,
                    "score": a.score,
                    "recommendations": a.recommendations,
                    "created_at": a.created_at
                }
                for a in analyses
            ]
        finally:
            await session.close()

# Создаем экземпляр базы данных
db = Database()

class Operations:
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Получает пользователя по ID"""
        async with self.get_session() as session:
            stmt = select(User).where(User.id == user_id)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def get_user(self, telegram_id: int) -> Optional[User]:
        """Получает пользователя по telegram_id"""
        async with self.get_session() as session:
            stmt = select(User).where(User.telegram_id == telegram_id)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def save_user(self, user: User):
        """Сохраняет пользователя"""
        async with self.get_session() as session:
            session.add(user)
            await session.commit()

    async def get_achievement(self, user_id: int, achievement_id: str) -> Optional[Achievement]:
        """Получает конкретное достижение пользователя"""
        async with self.get_session() as session:
            stmt = select(Achievement).where(
                and_(
                    Achievement.user_id == user_id,
                    Achievement.achievement_id == achievement_id
                )
            )
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def get_user_stats(self, user_id: int) -> Dict:
        """Получает статистику пользователя"""
        async with self.get_session() as session:
            achievements = await self.get_user_achievements(user_id)
            workouts = await self.get_workout_sessions(user_id)
            return {
                "achievements_count": len(achievements),
                "total_points": sum(a.points for a in achievements),
                "workouts_completed": len(workouts),
                "consecutive_days": await self._calculate_streak(user_id)
            }

    async def _calculate_streak(self, user_id: int) -> int:
        """Вычисляет текущую серию дней"""
        async with self.SessionLocal() as session:
            stmt = select(WorkoutSession).where(
                WorkoutSession.user_id == user_id
            ).order_by(WorkoutSession.created_at.desc())
            result = await session.execute(stmt)
            sessions = list(result.scalars().all())  # Преобразуем в список
            
            if not sessions:
                return 0
                
            streak = 1
            last_date = sessions[0].created_at.date()
            
            for session in sessions[1:]:
                current_date = session.created_at.date()
                if (last_date - current_date).days == 1:
                    streak += 1
                    last_date = current_date
                else:
                    break
            
            return streak 
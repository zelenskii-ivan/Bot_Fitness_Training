import os
import sys
from pathlib import Path
import pytest
import pytest_asyncio
import asyncio
from services import workout_analyzer

# Добавляем путь к текущей директории
sys.path.insert(0, str(Path(__file__).parent))

# Конфигурация для pytest-asyncio
pytest_plugins = ("pytest_asyncio",)

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest_asyncio.fixture(scope="session")
async def init_test_db():
    """Initialize test database before running tests."""
    from src.database.operations import db
    await db.init_db()
    yield db
    # Здесь можно добавить очистку базы данных после тестов

@pytest.fixture(scope="session")
async def database():
    """Initialize test database."""
    from src.database.operations import db
    await db.init_db()
    return db

# Устанавливаем режим asyncio через pytest.ini вместо кода 

@pytest.mark.asyncio
async def test_analysis_history(init_test_db):
    """Тест истории анализов"""
    user_id = 12345
    
    # Создаем тестовые данные
    await init_test_db.create_technique_analysis(
        user_id=user_id,
        exercise_type="squat",
        score=8.5,
        recommendations="Good form"
    )

    # Получаем историю
    history = await workout_analyzer.get_analysis_history(user_id)
    assert isinstance(history, list)

    # Получаем отчет о прогрессе
    report = await workout_analyzer.get_progress_report(user_id, "squat")
    assert isinstance(report, dict)
    assert "average_score" in report 
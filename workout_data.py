from typing import List, Dict, Optional

class Workout:
    def __init__(self, name: str, sets: int, reps: int, weight: float, day: str, completed_weight: Optional[float] = None, completed_reps: Optional[int] = None):
        self.name = name
        self.sets = sets
        self.reps = reps
        self.weight = weight
        self.day = day
        self.completed_weight = completed_weight
        self.completed_reps = completed_reps

    def to_dict(self):
        return {
            "name": self.name,
            "sets": self.sets,
            "reps": self.reps,
            "weight": self.weight,
            "day": self.day,
            "completed_weight": self.completed_weight,
            "completed_reps": self.completed_reps
        }

    @staticmethod
    def from_dict(data: dict):
        return Workout(
            name=data["name"],
            sets=data["sets"],
            reps=data["reps"],
            weight=data["weight"],
            day=data["day"],
            completed_weight=data.get("completed_weight"),
            completed_reps=data.get("completed_reps")
        )

# Дни недели
days_of_week = ["Понедельник", "Вторник", "Четверг", "Пятница"]

# Базовые веса для упражнений
base_weights = {
    "Становая тяга": 120,
    "Подтягивания с весом": 25,
    "Горизонтальная тяга": 80,
    "Тяга вертикального блока": 70,
    "Тяга штанги в наклоне": 100,
    "Подъем штанги на бицепс": 55,
    "Подъем гантелей на бицепс": 20,
    "Молотки с гантелями": 15,
    "Приседания со штангой": 140,
    "Жим ногами": 240,
    "Выпады": 60,
    "Мёртвая тяга": 120,
    "Сгибание ног в тренажере": 65,
    "Жим штанги лёжа": 110,
    "Жим на наклонной скамье": 85,
    "Разводка гантелей лёжа": 20,
    "Французский жим": 40,
    "Отжимания на брусьях": 25,
    "Жим штанги сидя": 75,
    "Махи гантелями в стороны": 15,
    "Тяга штанги к подбородку": 60,
    "Шраги со штангой": 150,
    "Скручивания на пресс": 0
}

# Данные для тренировок
workout_data = {
    "Понедельник": [
        Workout(name="Становая тяга", sets=5, reps=8, weight=120, day="Понедельник"),
        Workout(name="Подтягивания с весом", sets=4, reps=8, weight=25, day="Понедельник"),
        Workout(name="Горизонтальная тяга", sets=4, reps=10, weight=80, day="Понедельник"),
        Workout(name="Тяга вертикального блока", sets=4, reps=10, weight=70, day="Понедельник"),
        Workout(name="Тяга штанги в наклоне", sets=5, reps=8, weight=100, day="Понедельник"),
        Workout(name="Подъем штанги на бицепс", sets=4, reps=8, weight=55, day="Понедельник"),
        Workout(name="Подъем гантелей на бицепс", sets=4, reps=10, weight=20, day="Понедельник"),
        Workout(name="Молотки с гантелями", sets=4, reps=10, weight=15, day="Понедельник")
    ],
    "Вторник": [
        Workout(name="Приседания со штангой", sets=5, reps=12, weight=140, day="Вторник"),
        Workout(name="Жим ногами", sets=5, reps=12, weight=240, day="Вторник"),
        Workout(name="Выпады", sets=4, reps=10, weight=60, day="Вторник"),
        Workout(name="Мёртвая тяга", sets=4, reps=8, weight=120, day="Вторник"),
        Workout(name="Сгибание ног в тренажере", sets=4, reps=12, weight=65, day="Вторник")
    ],
    "Четверг": [
        Workout(name="Жим штанги лёжа", sets=5, reps=8, weight=110, day="Четверг"),
        Workout(name="Жим на наклонной скамье", sets=4, reps=8, weight=85, day="Четверг"),
        Workout(name="Разводка гантелей лёжа", sets=4, reps=10, weight=20, day="Четверг"),
        Workout(name="Французский жим", sets=4, reps=10, weight=40, day="Четверг"),
        Workout(name="Отжимания на брусьях", sets=4, reps=8, weight=25, day="Четверг")
    ],
    "Пятница": [
        Workout(name="Жим штанги сидя", sets=5, reps=8, weight=75, day="Пятница"),
        Workout(name="Махи гантелями в стороны", sets=4, reps=12, weight=15, day="Пятница"),
        Workout(name="Тяга штанги к подбородку", sets=4, reps=10, weight=60, day="Пятница"),
        Workout(name="Шраги со штангой", sets=4, reps=12, weight=150, day="Пятница"),
        Workout(name="Скручивания на пресс", sets=4, reps=20, weight=0, day="Пятница")
    ]
} 
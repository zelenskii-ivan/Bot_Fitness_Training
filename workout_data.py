from typing import List, Dict, Optional
from dataclasses import dataclass

# Дни недели
days_of_week = {
    0: "Понедельник",
    1: "Вторник",
    2: "Среда",
    3: "Четверг",
    4: "Пятница",
    5: "Суббота",
    6: "Воскресенье"
}

# Базовые веса
base_weights = {
    "male": {
        "bench_press": 60,
        "squat": 80,
        "deadlift": 100
    },
    "female": {
        "bench_press": 30,
        "squat": 40,
        "deadlift": 50
    }
}

# Дни тренировок
male_days = ["Понедельник", "Среда", "Пятница"]
female_days = ["Понедельник", "Среда", "Пятница"]

@dataclass
class Workout:
    name: str
    sets: int
    reps: str
    weight: float
    day: str

# Мужская программа
male_workout_data = {
    "Понедельник": [
        Workout(name="Становая тяга", sets=5, reps="8-12", weight=120, day="Понедельник"),
        Workout(name="Подтягивания с весом", sets=4, reps="8-12", weight=25, day="Понедельник"),
        Workout(name="Горизонтальная тяга", sets=4, reps="10-12", weight=80, day="Понедельник"),
        Workout(name="Тяга вертикального блока", sets=4, reps="10-12", weight=70, day="Понедельник"),
        Workout(name="Тяга штанги в наклоне", sets=5, reps="8-12", weight=100, day="Понедельник"),
        Workout(name="Подъем штанги на бицепс", sets=4, reps="8-12", weight=55, day="Понедельник"),
    ],
    "Вторник": [
        Workout(name="Приседания со штангой", sets=5, reps="12-14", weight=140, day="Вторник"),
        Workout(name="Жим ногами", sets=5, reps="12-14", weight=240, day="Вторник"),
        Workout(name="Выпады", sets=4, reps="10-12", weight=60, day="Вторник"),
        Workout(name="Сгибание ног в тренажере", sets=4, reps="12-14", weight=65, day="Вторник"),
    ],
    "Четверг": [
        Workout(name="Жим штанги лёжа", sets=5, reps="8-12", weight=110, day="Четверг"),
        Workout(name="Жим гантелей на наклонной", sets=4, reps="8-12", weight=35, day="Четверг"),
        Workout(name="Разводка гантелей лёжа", sets=4, reps="10-12", weight=20, day="Четверг"),
        Workout(name="Французский жим", sets=4, reps="10-12", weight=40, day="Четверг"),
    ],
    "Пятница": [
        Workout(name="Жим штанги сидя", sets=5, reps="8-12", weight=75, day="Пятница"),
        Workout(name="Махи гантелями в стороны", sets=4, reps="12-14", weight=15, day="Пятница"),
        Workout(name="Тяга штанги к подбородку", sets=4, reps="10-12", weight=60, day="Пятница"),
        Workout(name="Шраги со штангой", sets=4, reps="12-14", weight=150, day="Пятница"),
    ]
}

# Женская программа
female_workout_data = {
    "Понедельник": [
        Workout(name="Приседания со штангой", sets=4, reps="12-15", weight=40, day="Понедельник"),
        Workout(name="Жим ногами", sets=4, reps="15-18", weight=80, day="Понедельник"),
        Workout(name="Выпады с гантелями", sets=3, reps="12-15", weight=10, day="Понедельник"),
        Workout(name="Сгибание ног в тренажере", sets=3, reps="15-18", weight=30, day="Понедельник"),
        Workout(name="Ягодичный мостик", sets=4, reps="15-18", weight=40, day="Понедельник"),
    ],
    "Среда": [
        Workout(name="Жим гантелей лежа", sets=4, reps="12-15", weight=12, day="Среда"),
        Workout(name="Тяга верхнего блока", sets=4, reps="12-15", weight=35, day="Среда"),
        Workout(name="Махи гантелями в стороны", sets=3, reps="15-18", weight=5, day="Среда"),
        Workout(name="Тяга гантели в наклоне", sets=3, reps="12-15", weight=12, day="Среда"),
        Workout(name="Отжимания от скамьи", sets=3, reps="12-15", weight=0, day="Среда"),
    ],
    "Пятница": [
        Workout(name="Румынская тяга", sets=4, reps="12-15", weight=40, day="Пятница"),
        Workout(name="Приседания в смите", sets=4, reps="15-18", weight=40, day="Пятница"),
        Workout(name="Болгарские сплит-приседания", sets=3, reps="12-15", weight=8, day="Пятница"),
        Workout(name="Подъемы на носки", sets=4, reps="20-25", weight=40, day="Пятница"),
        Workout(name="Гиперэкстензия", sets=3, reps="15-18", weight=10, day="Пятница"),
    ]
}

workout_data = {**male_workout_data, **female_workout_data} 
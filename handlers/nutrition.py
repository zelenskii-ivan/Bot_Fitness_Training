from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging
from handlers.premium import check_premium
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router(name='nutrition')
logger = logging.getLogger(__name__)

DIET_TEMPLATES = {
    "bulk": """
🏋️‍♂️ План питания для набора массы:

Приём пищи 1 (8:00):
• Овсянка - 100г
• Протеин - 30г
• Банан - 1шт
• Орехи - 30г

Приём пищи 2 (11:00):
• Гречка - 100г
• Куриная грудка - 200г
• Овощи - 150г

Приём пищи 3 (14:00):
• Рис - 100г
• Говядина - 200г
• Авокадо - 1шт

Приём пищи 4 (17:00):
• Творог 5% - 200г
• Мёд - 20г
• Фрукты - 200г

Приём пищи 5 (20:00):
• Яйца - 4шт
• Индейка - 200г
• Овощи - 200г

Общий калораж: ~3000 ккал
Белки: 180г
Жиры: 100г
Углеводы: 350г
    """,
    "cut": """
✂️ План питания для сушки:

Приём пищи 1 (8:00):
• Яичные белки - 4шт
• Овсянка - 50г
• Протеин - 30г

Приём пищи 2 (11:00):
• Куриная грудка - 150г
• Овощи - 200г
• Рис - 50г

Приём пищи 3 (14:00):
• Рыба - 200г
• Салат - 150г
• Гречка - 50г

Приём пищи 4 (17:00):
• Творог 0% - 200г
• Ягоды - 100г

Приём пищи 5 (20:00):
• Индейка - 150г
• Овощи - 200г

Общий калораж: ~1800 ккал
Белки: 160г
Жиры: 40г
Углеводы: 150г
    """
}

class FoodInput(StatesGroup):
    waiting_for_food = State()

async def generate_diet_plan(user_data: dict) -> str:
    """Генерирует план питания"""
    goal = user_data.get('goal', 'набор массы')
    
    if 'набор' in goal.lower():
        return DIET_TEMPLATES['bulk']
    elif 'сушка' in goal.lower() or 'похуд' in goal.lower():
        return DIET_TEMPLATES['cut']
    else:
        return """🏋️‍♂️ План питания для похудения:

{ Приём пищи 1 (8:00):

Овсянка - 50г
Яичные белки - 3шт
Яблоко - 1шт
Приём пищи 2 (11:00):

Куриная грудка - 150г
Овощи (например, брокколи, огурцы, помидоры) - 200г
Киноа - 50г
Приём пищи 3 (14:00):

Рыба (например, лосось или минтай) - 150г
Салат из свежих овощей с оливковым маслом - 150г
Бурый рис - 50г
Приём пищи 4 (17:00):

Творог 0% - 150г
Грецкие орехи - 20г
Ягоды (например, черника или клубника) - 100г
Приём пищи 5 (20:00):

Индейка - 150г
Овощи на пару (например, кабачки, морковь) - 200г
Общий калораж: ~1800-2000 ккал
Белки: 150-160г
Жиры: 50-60г
Углеводы: 150-180г""" 

@router.message(F.text == "🍽 Трекер питания")
async def show_nutrition(message: types.Message):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Дневник питания", callback_data="food_diary")
        builder.button(text="🥗 Рецепты", callback_data="recipes")
        builder.button(text="📊 Калькулятор КБЖУ", callback_data="calc_kcal")
        builder.adjust(1)
        
        await message.answer(
            "🍽 Трекер питания\n\n"
            "• Ведите дневник питания\n"
            "• Считайте калории\n"
            "• Следите за прогрессом",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_nutrition: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")

@router.callback_query(F.data == "food_diary")
async def show_food_diary(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="➕ Добавить приём пищи", callback_data="add_meal")
        builder.button(text="📊 Статистика питания", callback_data="nutrition_stats")
        builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "📝 Дневник питания\n\n"
            "Сегодня:\n"
            "🍳 Завтрак: не записан\n"
            "🥗 Обед: не записан\n"
            "🍽 Ужин: не записан\n\n"
            "Калории: 0/2000 ккал",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_food_diary: {e}")

@router.callback_query(F.data == "back_to_nutrition")
async def back_to_nutrition(callback: types.CallbackQuery):
    await show_nutrition(callback.message)

@router.callback_query(F.data == "meal_plan")
async def show_diet_goals(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="🎯 Набор массы", callback_data="diet_bulk")
    builder.button(text="✂️ Сушка", callback_data="diet_cut")
    builder.button(text="⚖️ Поддержание", callback_data="diet_maintain")
    builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "🥗 Выберите цель диеты:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("diet_"))
async def show_diet_plan(callback: types.CallbackQuery):
    diet_type = callback.data.split('_')[1]
    
    if diet_type not in DIET_TEMPLATES:
        await callback.message.edit_text("⚠️ План питания в разработке")
        return
        
    builder = InlineKeyboardBuilder()
    builder.button(text="💾 Сохранить план", callback_data=f"save_diet_{diet_type}")
    builder.button(text="🔙 Назад", callback_data="meal_plan")
    builder.adjust(1)
    
    await callback.message.edit_text(
        DIET_TEMPLATES[diet_type],
        reply_markup=builder.as_markup()
    )

@router.callback_query(lambda c: c.data == "show_supplements")
async def show_supplements(callback: types.CallbackQuery):
    text = (
        "💊 Рекомендуемые добавки:\n\n"
        "1. Основные:\n"
        "   • Протеин 🥛\n"
        "   • Креатин 💪\n"
        "   • Витамины и минералы 🍎\n\n"
        "2. Дополнительные:\n"
        "   • BCAA 🔄\n"
        "   • Омега-3 🐟\n"
        "   • Предтреник ⚡️\n\n"
        "❗️ Помните: добавки не заменяют правильное питание"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📝 Подробнее о добавках", callback_data="supplements_info")
    builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())

@router.callback_query(lambda c: c.data == "show_pharma")
async def show_pharma(callback: types.CallbackQuery):
    # Проверяем премиум-доступ
    if not await check_premium(callback.from_user.id, 'pharma_info'):
        builder = InlineKeyboardBuilder()
        builder.button(text="💎 Получить доступ", callback_data="buy_premium_pharma_info")
        builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "🔒 Этот раздел доступен только премиум-пользователям\n\n"
            "Получите доступ к информации о фармакологии и продвинутым рекомендациям!",
            reply_markup=builder.as_markup()
        )
        return
    
    text = (
        "⚠️ Важное предупреждение:\n\n"
        "Использование фармакологических препаратов:\n"
        "1. Требует консультации с врачом\n"
        "2. Может иметь серьезные побочные эффекты\n"
        "3. Запрещено в некоторых видах спорта\n\n"
        "❗️ Рекомендуем сначала достичь максимума натурально"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📚 Узнать больше", callback_data="pharma_info")
    builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup())

@router.callback_query(F.data == "individual_diet")
async def show_individual_diet(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    
    if not await check_premium(user_id, "individual_diet"):
        builder = InlineKeyboardBuilder()
        builder.button(text="💎 Получить премиум", callback_data="get_premium")
        builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "⭐️ Индивидуальные планы питания доступны только в премиум-версии!\n\n"
            "Преимущества:\n"
            "• Персональный расчет КБЖУ\n"
            "• Учет ваших предпочтений\n"
            "• Корректировка плана питания\n"
            "• Консультации диетолога",
            reply_markup=builder.as_markup()
        )
        return
    
    # Код для премиум-пользователей
    builder = InlineKeyboardBuilder()
    builder.button(text="🔄 Сгенерировать план", callback_data="generate_diet")
    builder.button(text="👨‍⚕️ Консультация", callback_data="diet_consult")
    builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "🥗 Индивидуальный план питания\n\n"
        "• Укажите свои цели\n"
        "• Отметьте предпочтения\n"
        "• Получите персональный план",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "pharma_info")
async def show_pharma_info(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    
    if not await check_premium(user_id, "pharma"):
        builder = InlineKeyboardBuilder()
        builder.button(text="💎 Получить премиум", callback_data="get_premium")
        builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
        builder.adjust(1)
        
        await callback.message.edit_text(
            "⭐️ Раздел фармакологии доступен только в премиум-версии!\n\n"
            "В разделе вы найдете:\n"
            "• Безопасные препараты\n"
            "• Схемы приема\n"
            "• Консультации специалиста\n"
            "• Анализ рисков",
            reply_markup=builder.as_markup()
        )
        return
    
    # Код для премиум-пользователей
    builder = InlineKeyboardBuilder()
    builder.button(text="📚 База знаний", callback_data="pharma_base")
    builder.button(text="👨‍⚕️ Консультация", callback_data="pharma_consult")
    builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
    builder.adjust(1)
    
    await callback.message.edit_text(
        "💊 Фармакология\n\n"
        "⚠️ Важно: вся информация предоставляется\n"
        "исключительно в образовательных целях.\n\n"
        "Перед применением необходима\n"
        "консультация специалиста!",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data == "add_meal")
async def process_add_meal(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="🍳 Завтрак", callback_data="meal_breakfast")
        builder.button(text="🥗 Обед", callback_data="meal_lunch")
        builder.button(text="🍖 Ужин", callback_data="meal_dinner")
        builder.button(text="🥪 Перекус", callback_data="meal_snack")
        builder.button(text="🔙 Назад", callback_data="food_diary")
        builder.adjust(2, 2, 1)
        
        await callback.message.edit_text(
            "🍽 Добавление приема пищи\n\n"
            "Выберите тип приема пищи:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in process_add_meal: {e}")

@router.callback_query(F.data.startswith("meal_"))
async def process_meal_type(callback: types.CallbackQuery):
    try:
        meal_type = callback.data.replace("meal_", "")
        meal_names = {
            "breakfast": "Завтрак",
            "lunch": "Обед",
            "dinner": "Ужин",
            "snack": "Перекус"
        }
        
        builder = InlineKeyboardBuilder()
        builder.button(text="🥗 Выбрать из списка", callback_data=f"select_food_{meal_type}")
        builder.button(text="➕ Добавить новое", callback_data=f"add_food_{meal_type}")
        builder.button(text="🔙 Назад", callback_data="add_meal")
        builder.adjust(1)
        
        await callback.message.edit_text(
            f"🍽 {meal_names[meal_type]}\n\n"
            "Выберите действие:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in process_meal_type: {e}")

@router.callback_query(F.data == "nutrition_stats")
async def show_nutrition_stats(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="📊 За неделю", callback_data="nutrition_week")
        builder.button(text="📈 За месяц", callback_data="nutrition_month")
        builder.button(text="📅 За все время", callback_data="nutrition_all")
        builder.button(text="🔙 Назад", callback_data="food_diary")
        builder.adjust(2, 1, 1)
        
        await callback.message.edit_text(
            "📊 Статистика питания\n\n"
            "Сегодня:\n"
            "• Калории: 0/2000 ккал\n"
            "• Белки: 0/150 г\n"
            "• Жиры: 0/67 г\n"
            "• Углеводы: 0/250 г\n\n"
            "Выберите период для подробной статистики:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_nutrition_stats: {e}")

@router.callback_query(F.data.startswith("nutrition_"))
async def show_nutrition_period(callback: types.CallbackQuery):
    try:
        period = callback.data.replace("nutrition_", "")
        period_names = {
            "week": "за неделю",
            "month": "за месяц",
            "all": "за все время"
        }
        
        builder = InlineKeyboardBuilder()
        builder.button(text="📊 Подробнее", callback_data=f"nutrition_detail_{period}")
        builder.button(text="🔙 Назад", callback_data="nutrition_stats")
        builder.adjust(1)
        
        await callback.message.edit_text(
            f"📈 Статистика питания {period_names[period]}\n\n"
            "Средние показатели:\n"
            "• Калории: 0 ккал/день\n"
            "• Белки: 0 г/день\n"
            "• Жиры: 0 г/день\n"
            "• Углеводы: 0 г/день\n\n"
            "Соблюдение нормы:\n"
            "• Калории: 0%\n"
            "• Белки: 0%\n"
            "• Жиры: 0%\n"
            "• Углеводы: 0%",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_nutrition_period: {e}")

@router.callback_query(F.data == "calc_kcal")
async def show_kcal_calculator(callback: types.CallbackQuery):
    try:
        builder = InlineKeyboardBuilder()
        builder.button(text="👨 Для мужчин", callback_data="calc_male")
        builder.button(text="👩 Для женщин", callback_data="calc_female")
        builder.button(text="🔙 Назад", callback_data="back_to_nutrition")
        builder.adjust(2, 1)
        
        await callback.message.edit_text(
            "📊 Калькулятор КБЖУ\n\n"
            "Выберите пол для расчета нормы калорий:",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_kcal_calculator: {e}")

@router.callback_query(F.data.startswith("select_food_"))
async def show_food_list(callback: types.CallbackQuery):
    try:
        meal_type = callback.data.replace("select_food_", "")
        meal_names = {
            "breakfast": "Завтрак",
            "lunch": "Обед",
            "dinner": "Ужин",
            "snack": "Перекус"
        }
        
        builder = InlineKeyboardBuilder()
        # Добавляем примеры продуктов
        builder.button(text="🥚 Яичница (150 ккал)", callback_data=f"food_eggs_{meal_type}")
        builder.button(text="🥣 Овсянка (120 ккал)", callback_data=f"food_oats_{meal_type}")
        builder.button(text="🥗 Салат (80 ккал)", callback_data=f"food_salad_{meal_type}")
        builder.button(text="🍗 Куриная грудка (165 ккал)", callback_data=f"food_chicken_{meal_type}")
        builder.button(text="🔙 Назад", callback_data=f"meal_{meal_type}")
        builder.adjust(1)
        
        await callback.message.edit_text(
            f"🍽 Выберите продукт для {meal_names[meal_type].lower()}:\n\n"
            "Нажмите на продукт, чтобы добавить его",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_food_list: {e}")

@router.callback_query(F.data.startswith("add_food_"))
async def add_custom_food(callback: types.CallbackQuery, state: FSMContext):
    try:
        meal_type = callback.data.replace("add_food_", "")
        meal_names = {
            "breakfast": "Завтрак",
            "lunch": "Обед",
            "dinner": "Ужин",
            "snack": "Перекус"
        }
        
        await state.set_state(FoodInput.waiting_for_food)
        await state.update_data(meal_type=meal_type)
        
        builder = InlineKeyboardBuilder()
        builder.button(text="🔙 Отмена", callback_data=f"meal_{meal_type}")
        builder.adjust(1)
        
        await callback.message.edit_text(
            f"🍽 Добавление продукта в {meal_names[meal_type].lower()}\n\n"
            "Напишите в следующем сообщении:\n"
            "1. Название продукта\n"
            "2. Вес в граммах\n"
            "3. Калорийность\n\n"
            "Пример:\n"
            "Куриная грудка 200г 330ккал",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in add_custom_food: {e}")

@router.message(FoodInput.waiting_for_food)
async def process_food_input(message: types.Message, state: FSMContext):
    try:
        data = await state.get_data()
        meal_type = data.get('meal_type')
        
        builder = InlineKeyboardBuilder()
        builder.button(text="➕ Добавить еще", callback_data=f"meal_{meal_type}")
        builder.button(text="📝 К дневнику", callback_data="food_diary")
        builder.adjust(1)
        
        await message.answer(
            f"✅ Продукт добавлен!\n\n"
            f"Введено: {message.text}\n\n"
            "Выберите действие:",
            reply_markup=builder.as_markup()
        )
        
        await state.clear()
    except Exception as e:
        logger.error(f"Error in process_food_input: {e}")

@router.callback_query(F.data.startswith("nutrition_detail_"))
async def show_nutrition_details(callback: types.CallbackQuery):
    try:
        period = callback.data.replace("nutrition_detail_", "")
        period_names = {
            "week": "за неделю",
            "month": "за месяц",
            "all": "за все время"
        }
        
        builder = InlineKeyboardBuilder()
        builder.button(text="📊 График", callback_data=f"nutrition_graph_{period}")
        builder.button(text="📥 Экспорт", callback_data=f"nutrition_export_{period}")
        builder.button(text="🔙 Назад", callback_data=f"nutrition_{period}")
        builder.adjust(2, 1)
        
        await callback.message.edit_text(
            f"📊 Подробная статистика {period_names[period]}\n\n"
            "Калории:\n"
            "• Среднее: 0 ккал/день\n"
            "• Максимум: 0 ккал\n"
            "• Минимум: 0 ккал\n"
            "• Отклонение: ±0%\n\n"
            "Макронутриенты:\n"
            "Белки:\n"
            "• Среднее: 0 г/день\n"
            "• Норма: 0%\n\n"
            "Жиры:\n"
            "• Среднее: 0 г/день\n"
            "• Норма: 0%\n\n"
            "Углеводы:\n"
            "• Среднее: 0 г/день\n"
            "• Норма: 0%\n\n"
            "Режим питания:\n"
            "• Завтрак: 0%\n"
            "• Обед: 0%\n"
            "• Ужин: 0%\n"
            "• Перекусы: 0%",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in show_nutrition_details: {e}")

@router.callback_query(F.data.startswith("calc_"))
async def process_kcal_calc(callback: types.CallbackQuery):
    try:
        gender = callback.data.replace("calc_", "")
        
        if gender not in ["male", "female"]:
            await callback.message.edit_text("❌ Неверный выбор пола")
            return
            
        builder = InlineKeyboardBuilder()
        builder.button(text="🏃‍♂️ Низкая активность", callback_data=f"activity_low_{gender}")
        builder.button(text="🚶‍♂️ Средняя активность", callback_data=f"activity_medium_{gender}")
        builder.button(text="💪 Высокая активность", callback_data=f"activity_high_{gender}")
        builder.button(text="🔙 Назад", callback_data="calc_kcal")
        builder.adjust(1)
        
        gender_text = "мужчин" if gender == "male" else "женщин"
        
        await callback.message.edit_text(
            f"📊 Калькулятор КБЖУ для {gender_text}\n\n"
            "Выберите уровень физической активности:\n\n"
            "🏃‍♂️ Низкая - сидячая работа, редкие тренировки\n"
            "🚶‍♂️ Средняя - умеренная активность, 2-3 тренировки в неделю\n"
            "💪 Высокая - активный образ жизни, 4+ тренировок в неделю",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in process_kcal_calc: {e}")

@router.callback_query(F.data.startswith("activity_"))
async def process_activity_level(callback: types.CallbackQuery):
    try:
        data = callback.data.split("_")
        activity = data[1]
        gender = data[2]
        
        calories = {
            "male": {
                "low": 2200,
                "medium": 2500,
                "high": 2800
            },
            "female": {
                "low": 1800,
                "medium": 2000,
                "high": 2200
            }
        }
        
        activity_names = {
            "low": "низкой",
            "medium": "средней",
            "high": "высокой"
        }
        
        gender_text = "мужчин" if gender == "male" else "женщин"
        cal = calories[gender][activity]
        protein = int(cal * 0.3 / 4)  # 30% от калорий
        fats = int(cal * 0.25 / 9)    # 25% от калорий
        carbs = int(cal * 0.45 / 4)   # 45% от калорий
        
        builder = InlineKeyboardBuilder()
        builder.button(text="📝 Сохранить норму", callback_data=f"save_norm_{cal}")
        builder.button(text="🔄 Пересчитать", callback_data="calc_kcal")
        builder.button(text="🔙 Назад", callback_data=f"calc_{gender}")
        builder.adjust(1)
        
        await callback.message.edit_text(
            f"📊 Расчет КБЖУ для {gender_text}\n"
            f"При {activity_names[activity]} активности:\n\n"
            f"Калории: {cal} ккал\n"
            f"Белки: {protein}г\n"
            f"Жиры: {fats}г\n"
            f"Углеводы: {carbs}г\n\n"
            "Это базовые рекомендации. Для точного расчета\n"
            "необходима консультация специалиста.",
            reply_markup=builder.as_markup()
        )
    except Exception as e:
        logger.error(f"Error in process_activity_level: {e}") 
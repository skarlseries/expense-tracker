from datetime import datetime

ACHIEVEMENTS = [
    {
        "id": "first_expense",
        "icon": "🌱",
        "title": "Первый шаг",
        "description": "Добавлен первый расход",
    },
    {
        "id": "ten_expenses",
        "icon": "📝",
        "title": "Постоянный учёт",
        "description": "Внесено 10 расходов",
    },
    {
        "id": "fifty_expenses",
        "icon": "📚",
        "title": "Летописец бюджета",
        "description": "Внесено 50 расходов",
    },
    {
        "id": "first_category",
        "icon": "🏷️",
        "title": "Организатор",
        "description": "Создана своя категория расходов",
    },
    {
        "id": "five_categories",
        "icon": "🗂️",
        "title": "Систематизатор",
        "description": "В списке есть не менее 5 категорий",
    },
    {
        "id": "no_overspend_month",
        "icon": "🛡️",
        "title": "Железная дисциплина",
        "description": "Текущий месяц без единого превышения лимита",
    },
    {
        "id": "all_within_limit_ever",
        "icon": "🏅",
        "title": "Образцовый бюджет",
        "description": "Хотя бы один месяц полностью в рамках всех лимитов",
    },
    {
        "id": "big_expense",
        "icon": "💸",
        "title": "Крупная трата",
        "description": "Внесён расход на сумму от 10 000 ₽",
    },
    {
        "id": "custom_theme",
        "icon": "🎨",
        "title": "Свой стиль",
        "description": "Выбрана своя цветовая тема приложения",
    },
    {
        "id": "dressed_mascot",
        "icon": "🎩",
        "title": "Модник",
        "description": "Монете подобран хотя бы один предмет гардероба",
    },
]

def _month_summary_all_within_limit(summary_rows):
    limited = [r for r in summary_rows if (r["monthly_limit"] or 0) > 0]
    if not limited:
        return False
    return all((r["total_spent"] or 0) <= (r["monthly_limit"] or 0) for r in limited)

def check_achievements(db, used_custom_theme=False, mascot_outfit=None):
    unlocked = set()

    all_expenses = db.get_expenses()
    expense_count = len(all_expenses)

    if expense_count >= 1:
        unlocked.add("first_expense")
    if expense_count >= 10:
        unlocked.add("ten_expenses")
    if expense_count >= 50:
        unlocked.add("fifty_expenses")

    if any((exp["amount"] or 0) >= 10000 for exp in all_expenses):
        unlocked.add("big_expense")

    categories = db.get_categories()

    default_names = {
        "Продукты", "Кофе и кафе", "Транспорт", "Такси", "Развлечения",
        "Одежда", "Здоровье", "Маркетплейсы", "Игры", "Подписки",
        "Доставка еды", "Красота и уход", "Прочее",
    }
    if any(cat["name"] not in default_names for cat in categories):
        unlocked.add("first_category")
    if len(categories) >= 5:
        unlocked.add("five_categories")

    now = datetime.now()
    current_summary = db.get_monthly_summary(now.year, now.month)
    if (
        any((row["expense_count"] or 0) > 0 for row in current_summary)
        and _month_summary_all_within_limit(current_summary)
    ):
        unlocked.add("no_overspend_month")

    for ym in db.get_available_months():
        year, month = ym.split("-")
        summary = db.get_monthly_summary(int(year), int(month))
        if summary and _month_summary_all_within_limit(summary):
            unlocked.add("all_within_limit_ever")
            break

    if used_custom_theme:
        unlocked.add("custom_theme")

    if mascot_outfit and any(v != "none" for v in mascot_outfit.values()):
        unlocked.add("dressed_mascot")

    return unlocked

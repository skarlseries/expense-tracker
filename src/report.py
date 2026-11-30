from datetime import datetime
from notifications import generate_notifications

MONTH_NAMES_RU = {
    1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
    5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
    9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь",
}


def _format_amount(value):
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


def build_monthly_report(db, year, month, include_empty=False):
    """Build a monthly report without treating category limits as expenses."""
    if (
        not isinstance(year, int) or isinstance(year, bool) or not 1 <= year <= 9999
        or not isinstance(month, int) or isinstance(month, bool) or not 1 <= month <= 12
    ):
        raise ValueError("Укажите корректные целые значения года и месяца.")
    summary_rows = db.get_monthly_summary(year, month)
    total_spent = sum(row["total_spent"] or 0 for row in summary_rows)
    total_limit = sum(row["monthly_limit"] or 0 for row in summary_rows)
    expense_count = sum(row["expense_count"] or 0 for row in summary_rows)
    notifications = generate_notifications(summary_rows)
    title = f"Отчёт по расходам за {MONTH_NAMES_RU[month].lower()} {year} года"

    rows_data = []
    for row in summary_rows:
        spent = row["total_spent"] or 0
        limit = row["monthly_limit"] or 0
        count = row["expense_count"] or 0
        if count == 0:
            status = "нет расходов"
        elif limit <= 0:
            status = "без лимита"
        elif spent > limit:
            status = "превышен"
        elif spent >= 0.8 * limit:
            status = "близко к лимиту"
        else:
            status = "в норме"
        rows_data.append({
            "category": row["category_name"],
            "spent": spent,
            "limit": limit,
            "count": count,
            "status": status,
        })

    visible_rows = [row for row in rows_data if include_empty or row["count"] > 0]
    lines = [title, "=" * len(title), ""]
    if expense_count == 0:
        lines.extend([
            "За выбранный месяц расходов нет.",
            "Записи других месяцев сохранены. Выберите другой период.",
            "",
        ])

    if visible_rows:
        lines.extend(["Лимит/мес. — плановая сумма, а не расход.", ""])
        formatted = [(
            row["category"], _format_amount(row["spent"]),
            _format_amount(row["limit"]) if row["limit"] > 0 else "не задан",
            row["status"],
        ) for row in visible_rows]
        category_width = max([len("Категория")] + [len(row[0]) for row in formatted])
        spent_width = max([len("Потрачено, ₽")] + [len(row[1]) for row in formatted])
        limit_width = max([len("Лимит/мес., ₽")] + [len(row[2]) for row in formatted])
        status_width = max([len("Статус")] + [len(row[3]) for row in formatted])
        header = (f"{'Категория':<{category_width}}  {'Потрачено, ₽':>{spent_width}}  "
                  f"{'Лимит/мес., ₽':>{limit_width}}  Статус")
        separator = "-" * (category_width + spent_width + limit_width + status_width + 6)
        lines.extend([header, separator])
        for category, spent_text, limit_text, status in formatted:
            lines.append(
                f"{category:<{category_width}}  {spent_text:>{spent_width}}  "
                f"{limit_text:>{limit_width}}  {status}"
            )
        lines.extend([separator, ""])

    lines.extend([
        f"Всего расходов за месяц: {_format_amount(total_spent)} ₽.",
        f"Количество операций: {expense_count}.",
        f"Месячные лимиты всех категорий: {_format_amount(total_limit)} ₽ (план, не расходы).",
    ])
    hidden_count = len(rows_data) - len(visible_rows)
    if hidden_count:
        lines.append(f"Категорий без расходов скрыто: {hidden_count}.")
    lines.extend(["", "Уведомления:"])
    lines.extend(f"  - {note}" for note in notifications)

    return {
        "year": year,
        "month": month,
        "title": title,
        "rows": rows_data,
        "visible_rows": visible_rows,
        "include_empty": bool(include_empty),
        "expense_count": expense_count,
        "total_spent": total_spent,
        "total_limit": total_limit,
        "notifications": notifications,
        "text": "\n".join(lines),
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

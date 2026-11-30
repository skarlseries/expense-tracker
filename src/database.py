import sqlite3
import os
import math
from datetime import datetime

DB_FILENAME = "expenses.db"

def get_db_path():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    if os.path.basename(base_dir) == "src":
        base_dir = os.path.dirname(base_dir)
    return os.path.join(base_dir, DB_FILENAME)

class Database:

    def __init__(self, db_path=None):
        self.db_path = db_path or get_db_path()
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        invalid = self.connection.execute("PRAGMA foreign_key_check").fetchall()
        if invalid:
            self.connection.close()
            raise ValueError("База содержит расходы без категории. Восстановите резервную копию.")
        self._create_tables()
        self._seed_default_categories()

    def _create_tables(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                monthly_limit REAL DEFAULT 0
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                date TEXT NOT NULL,
                comment TEXT,
                FOREIGN KEY (category_id) REFERENCES categories (id)
                    ON DELETE CASCADE
            )
            """
        )
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_expenses_date_category ON expenses(date, category_id)")
        # Validation triggers also protect databases created by earlier versions.
        for table, condition in [
            ("categories", "length(trim(NEW.name)) = 0 OR NEW.monthly_limit IS NULL OR NEW.monthly_limit < 0 OR NEW.monthly_limit > 1e12"),
            ("expenses", "NEW.amount IS NULL OR NEW.amount <= 0 OR NEW.amount > 1e12 OR length(NEW.date) != 10 OR NEW.date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' OR date(NEW.date, '+0 days') IS NULL OR date(NEW.date, '+0 days') != NEW.date")
        ]:
            for action in ("INSERT", "UPDATE"):
                cursor.execute(f"CREATE TRIGGER IF NOT EXISTS validate_{table}_{action.lower()} BEFORE {action} ON {table} WHEN {condition} BEGIN SELECT RAISE(ABORT, 'Invalid data'); END")
        self.connection.commit()

    @staticmethod
    def _validate_category(name, monthly_limit):
        if not name.strip():
            raise ValueError("Введите название категории.")
        if not math.isfinite(monthly_limit) or not 0 <= monthly_limit <= 1e12:
            raise ValueError("Лимит должен быть конечным числом от 0 до 1 трлн.")

    @staticmethod
    def _validate_expense(amount, date):
        if not math.isfinite(amount) or not 0 < amount <= 1e12:
            raise ValueError("Сумма должна быть конечным положительным числом до 1 трлн.")
        parsed = datetime.strptime(date, "%Y-%m-%d")
        if parsed.strftime("%Y-%m-%d") != date:
            raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД.")

    def _seed_default_categories(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) as cnt FROM categories")
        count = cursor.fetchone()["cnt"]
        if count == 0:
            defaults = [
                ("Продукты", 15000),
                ("Кофе и кафе", 3000),
                ("Транспорт", 4000),
                ("Такси", 3000),
                ("Развлечения", 5000),
                ("Одежда", 6000),
                ("Здоровье", 4000),
                ("Маркетплейсы", 8000),
                ("Игры", 3000),
                ("Подписки", 1500),
                ("Доставка еды", 4000),
                ("Красота и уход", 3000),
                ("Прочее", 3000),
            ]
            cursor.executemany(
                "INSERT INTO categories (name, monthly_limit) VALUES (?, ?)",
                defaults,
            )
            self.connection.commit()

    def get_categories(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name ASC")
        return cursor.fetchall()

    def add_category(self, name, monthly_limit=0):
        self._validate_category(name, monthly_limit)
        cursor = self.connection.cursor()
        cursor.execute(
            "INSERT INTO categories (name, monthly_limit) VALUES (?, ?)",
            (name.strip(), monthly_limit),
        )
        self.connection.commit()
        return cursor.lastrowid

    def update_category(self, category_id, name, monthly_limit):
        self._validate_category(name, monthly_limit)
        cursor = self.connection.cursor()
        cursor.execute(
            "UPDATE categories SET name = ?, monthly_limit = ? WHERE id = ?",
            (name.strip(), monthly_limit, category_id),
        )
        self.connection.commit()

    def delete_category(self, category_id):
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.connection.commit()

    def add_expense(self, category_id, amount, date=None, comment=""):
        date = date or datetime.now().strftime("%Y-%m-%d")
        self._validate_expense(amount, date)
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO expenses (category_id, amount, date, comment)
            VALUES (?, ?, ?, ?)
            """,
            (category_id, amount, date, comment),
        )
        self.connection.commit()
        return cursor.lastrowid

    def update_expense(self, expense_id, category_id, amount, date, comment=""):
        self._validate_expense(amount, date)
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE expenses
            SET category_id = ?, amount = ?, date = ?, comment = ?
            WHERE id = ?
            """,
            (category_id, amount, date, comment, expense_id),
        )
        self.connection.commit()

    def get_expense_by_id(self, expense_id):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT e.id, e.amount, e.date, e.comment,
                   c.id AS category_id, c.name AS category_name
            FROM expenses e
            JOIN categories c ON c.id = e.category_id
            WHERE e.id = ?
            """,
            (expense_id,),
        )
        return cursor.fetchone()

    def delete_expense(self, expense_id):
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.connection.commit()

    def get_expenses(self, year=None, month=None):
        query = """
            SELECT e.id, e.amount, e.date, e.comment,
                   c.id AS category_id, c.name AS category_name
            FROM expenses e
            JOIN categories c ON c.id = e.category_id
        """
        params = []
        if year and month:
            query += " WHERE strftime('%Y', e.date) = ? AND strftime('%m', e.date) = ?"
            params = [str(year), f"{int(month):02d}"]
        query += " ORDER BY e.date DESC, e.id DESC"

        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()

    def get_monthly_summary(self, year, month):
        query = """
            SELECT c.id AS category_id,
                   c.name AS category_name,
                   c.monthly_limit AS monthly_limit,
                   COALESCE(SUM(e.amount), 0) AS total_spent,
                   COUNT(e.id) AS expense_count
            FROM categories c
            LEFT JOIN expenses e
                ON e.category_id = c.id
                AND strftime('%Y', e.date) = ?
                AND strftime('%m', e.date) = ?
            GROUP BY c.id
            ORDER BY total_spent DESC
        """
        cursor = self.connection.cursor()
        cursor.execute(query, (str(year), f"{int(month):02d}"))
        return cursor.fetchall()

    def get_available_months(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT DISTINCT strftime('%Y-%m', date) AS ym
            FROM expenses
            ORDER BY ym DESC
            """
        )
        return [row["ym"] for row in cursor.fetchall()]

    def get_daily_totals(self, year, month):
        query = """
            SELECT strftime('%d', date) AS day, SUM(amount) AS total
            FROM expenses
            WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
            GROUP BY day
        """
        cursor = self.connection.cursor()
        cursor.execute(query, (str(year), f"{int(month):02d}"))
        totals_by_day = {int(row["day"]): row["total"] for row in cursor.fetchall()}

        import calendar
        days_in_month = calendar.monthrange(int(year), int(month))[1]
        return [
            {"day": d, "total": totals_by_day.get(d, 0.0)}
            for d in range(1, days_in_month + 1)
        ]

    def close(self):
        self.connection.close()

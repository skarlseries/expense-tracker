import sys
import os
import math
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import Database
from report import build_monthly_report, MONTH_NAMES_RU
from notifications import generate_notifications
from charts import draw_pie_chart, draw_bar_chart, draw_line_chart
from themes import THEMES, THEME_LABELS, THEME_ORDER, THEME_SWATCH_COLOR, build_custom_theme
from mascot import CoinMascot, MascotPanel, mood_for_summary_row, OUTFIT_CATALOG, DEFAULT_OUTFIT
from achievements import ACHIEVEMENTS, check_achievements

APP_TITLE = "Отслеживание расходов"
APP_VERSION = "1.0"

CATEGORY_ICONS = {
    "кофе": "☕", "кафе": "☕",
    "продукт": "🛒",
    "транспорт": "🚌", "такси": "🚕",
    "развлечен": "🎬",
    "одежд": "👕",
    "здоров": "💊",
    "маркетплейс": "📦", "wildberries": "📦", "ozon": "📦",
    "игр": "🎮", "steam": "🎮",
    "подписк": "🔁",
    "доставк": "🍔", "фастфуд": "🍔",
    "алкогол": "🍷",
    "красот": "💄",
    "книг": "📚",
    "путешеств": "✈️",
    "связь": "📶",
}

def icon_for_category(name):
    lowered = name.lower()
    for keyword, icon in CATEGORY_ICONS.items():
        if keyword in lowered:
            return icon
    return "💰"

def format_money(value):
    return f"{value:,.2f} ₽".replace(",", " ").replace(".", ",")

def clean_notification(note):
    if note.startswith(("⚠️", "🔶", "✅")):
        return note.split(" ", 1)[-1]
    return note

class Toast(tk.Toplevel):

    def __init__(self, parent, colors, title, message, kind="warning", duration=4200):
        super().__init__(parent)
        self.overrideredirect(True)
        self.configure(bg=colors["border"])
        try:
            self.attributes("-alpha", 0.0)
        except tk.TclError:
            pass
        self.attributes("-topmost", True)

        accent_map = {
            "warning": (colors["danger"], colors["danger_bg"], "⚠"),
            "info": (colors["accent"], colors["accent_light"], "🔔"),
            "success": (colors["success"], colors["success_bg"], "✅"),
        }
        fg, bg, icon = accent_map.get(kind, accent_map["info"])

        card = tk.Frame(self, bg=colors["surface"], padx=1, pady=1)
        card.pack(fill="both", expand=True, padx=1, pady=1)

        inner = tk.Frame(card, bg=colors["surface"], padx=14, pady=12)
        inner.pack(fill="both", expand=True)

        tk.Label(
            inner, text=icon, font=("Segoe UI Emoji", 16), bg=colors["surface"], fg=fg
        ).grid(row=0, column=0, rowspan=2, padx=(0, 10), sticky="n")

        tk.Label(
            inner, text=title, font=("Segoe UI", 10, "bold"),
            bg=colors["surface"], fg=colors["text"], anchor="w", justify="left"
        ).grid(row=0, column=1, sticky="w")

        tk.Label(
            inner, text=message, font=("Segoe UI", 10), wraplength=280,
            bg=colors["surface"], fg=colors["text_secondary"], anchor="w", justify="left"
        ).grid(row=1, column=1, sticky="w", pady=(2, 0))

        self.update_idletasks()
        self._position(parent)
        self._fade_in()
        self.after(duration, self._fade_out)

    def _position(self, parent):
        parent.update_idletasks()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        w, h = self.winfo_width(), self.winfo_height()
        x = px + pw - w - 24
        y = py + ph - h - 24
        self.geometry(f"+{x}+{y}")

    def _fade_in(self, alpha=0.0):
        alpha = min(alpha + 0.15, 1.0)
        try:
            self.attributes("-alpha", alpha)
        except tk.TclError:
            return
        if alpha < 1.0:
            self.after(15, lambda: self._fade_in(alpha))

    def _fade_out(self, alpha=1.0):
        alpha = max(alpha - 0.12, 0.0)
        try:
            self.attributes("-alpha", alpha)
        except tk.TclError:
            self.destroy()
            return
        if alpha > 0.0:
            self.after(15, lambda: self._fade_out(alpha))
        else:
            self.destroy()

class ExpenseTrackerApp(tk.Tk):

    def __init__(self, db_path=None):
        super().__init__()
        self.title(f"{APP_TITLE} v{APP_VERSION}")
        self.geometry("1060x720")
        self.minsize(920, 600)

        self.db = Database(db_path)

        self.theme_name = "light"
        self.custom_accent = "#7F77DD"
        self.colors = THEMES["light"]
        self._used_custom_theme = False

        self.mascot_outfit = dict(DEFAULT_OUTFIT)

        self._state = {
            "expense_category": None,
            "expense_amount": "",
            "expense_date": datetime.now().strftime("%Y-%m-%d"),
            "expense_comment": "",
            "filter_year": datetime.now().year,
            "filter_month": datetime.now().month,
            "filter_all_time": False,
            "category_name": "",
            "category_limit": "0",
            "charts_year": datetime.now().year,
            "charts_month": datetime.now().month,
            "report_year": datetime.now().year,
            "report_month": datetime.now().month,
            "report_include_empty": False,
            "active_tab": 0,
        }

        self._expenses_period = (self._state["filter_year"], self._state["filter_month"])
        self._charts_period = (self._state["charts_year"], self._state["charts_month"])
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        self._building_ui = True
        self._remember_form_state()
        for widget in self.winfo_children():
            widget.destroy()

        self.configure(bg=self.colors["bg"])
        self._configure_style()
        self._build_menu()

        header = tk.Frame(self, bg=self.colors["bg"], padx=20, pady=16)
        header.pack(fill="x")

        title_box = tk.Frame(header, bg=self.colors["bg"])
        title_box.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_box, text=APP_TITLE, font=("Segoe UI", 16, "bold"),
            bg=self.colors["bg"], fg=self.colors["text"]
        ).pack(anchor="w")
        tk.Label(
            title_box, text="Учёт трат по категориям и персональные уведомления о лимитах",
            font=("Segoe UI", 10), bg=self.colors["bg"], fg=self.colors["text_secondary"]
        ).pack(anchor="w", pady=(2, 0))

        self._build_theme_switcher(header)

        toolbar = tk.Frame(header, bg=self.colors["bg"])
        toolbar.pack(side="right", anchor="n", padx=(0, 14))

        ttk.Button(toolbar, text="Месяц с данными", command=self._show_latest_month).pack(
            side="left", padx=(0, 8)
        )
        self._header_icon_button(toolbar, "⤓", "Экспорт отчёта в файл", self._export_report)
        self._header_icon_button(toolbar, "?", "Справка", self._show_help)

        self._build_dashboard(self)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=20, pady=(12, 20))
        self._notebook = notebook

        self.tab_expenses = tk.Frame(notebook, bg=self.colors["bg"])
        self.tab_categories = tk.Frame(notebook, bg=self.colors["bg"])
        self.tab_charts = tk.Frame(notebook, bg=self.colors["bg"])
        self.tab_report = tk.Frame(notebook, bg=self.colors["bg"])
        self.tab_achievements = tk.Frame(notebook, bg=self.colors["bg"])

        notebook.add(self.tab_expenses, text="Расходы")
        notebook.add(self.tab_categories, text="Категории")
        notebook.add(self.tab_charts, text="Дашборд")
        notebook.add(self.tab_report, text="Отчёт")
        notebook.add(self.tab_achievements, text="Достижения")

        self._build_expenses_tab()
        self._build_categories_tab()
        self._build_charts_tab()
        self._build_report_tab()
        self._build_achievements_tab()

        try:
            notebook.select(self._state["active_tab"])
        except (tk.TclError, IndexError):
            pass
        notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        self._building_ui = False
        self._refresh_categories()
        self._refresh_expenses(show_errors=False)
        self._refresh_dashboard()
        self._refresh_charts(show_errors=False, apply_period=False)
        if hasattr(self, "_last_report"):
            self._display_report(self._last_report)
        self._refresh_achievements()
        self._fit_minimum_window()

    def _fit_minimum_window(self):
        """Reserve space for the table when the OS scales fonts and controls."""
        self.update_idletasks()
        tabs = (self.tab_expenses, self.tab_categories, self.tab_charts,
                self.tab_report, self.tab_achievements)
        notebook_extra = self._notebook.winfo_reqheight() - max(
            tab.winfo_reqheight() for tab in tabs
        )
        outside_notebook = self.winfo_reqheight() - self._notebook.winfo_reqheight()
        fixed_expense_height = (
            self.tab_expenses.winfo_reqheight() - self._expenses_table_outer.winfo_reqheight()
        )
        style = ttk.Style(self)
        row_height = int(style.lookup("Treeview", "rowheight") or 28)
        table_minimum = row_height * 3 + self.expenses_hscroll.winfo_reqheight() + 42
        minimum_height = max(
            600, outside_notebook + notebook_extra + fixed_expense_height + table_minimum
        )
        minimum_width = max(920, self.tab_expenses.winfo_reqwidth() + 44)
        self.minsize(
            min(minimum_width, max(640, self.winfo_screenwidth() - 60)),
            min(minimum_height, max(480, self.winfo_screenheight() - 100)),
        )

    def _remember_form_state(self):
        for key in (
            "expense_category", "expense_amount", "expense_date", "expense_comment",
            "category_name", "category_limit", "filter_year", "filter_month",
            "charts_year", "charts_month", "report_year", "report_month",
            "report_include_empty",
        ):
            variable = getattr(self, f"{key}_var", None)
            if variable is not None:
                self._state[key] = variable.get()

    def _read_period(self, prefix, show_errors=True):
        try:
            year = int(getattr(self, f"{prefix}_year_var").get().strip())
            month = int(getattr(self, f"{prefix}_month_var").get().strip())
            if not 2000 <= year <= 2100 or not 1 <= month <= 12:
                raise ValueError
        except (TypeError, ValueError, tk.TclError):
            if show_errors:
                messagebox.showwarning(
                    APP_TITLE,
                    "Укажите год от 2000 до 2100 и месяц от 1 до 12 целыми числами.",
                )
            return None
        self._state[f"{prefix}_year"] = year
        self._state[f"{prefix}_month"] = month
        return year, month

    def _show_latest_month(self):
        months = self.db.get_available_months()
        if not months:
            messagebox.showinfo(APP_TITLE, "Пока нет расходов. Добавьте первую запись.")
            return
        year, month = map(int, months[0].split("-"))
        for prefix in ("filter", "charts", "report"):
            getattr(self, f"{prefix}_year_var").set(year)
            getattr(self, f"{prefix}_month_var").set(month)
        self._refresh_expenses(all_time=False)
        self._refresh_charts()
        self._generate_report()
        self._notebook.select(self.tab_expenses)

    def _on_tab_changed(self, event):
        try:
            self._state["active_tab"] = self._notebook.index(self._notebook.select())
        except tk.TclError:
            return
        if not self._building_ui:
            self._refresh_dashboard()

    def _configure_style(self):
        c = self.colors
        style = ttk.Style(self)

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", background=c["bg"], foreground=c["text"], font=("Segoe UI", 10))
        style.configure("TFrame", background=c["bg"])
        style.configure("TLabel", background=c["bg"], foreground=c["text"])
        style.configure("Card.TLabel", background=c["surface"], foreground=c["text"])

        style.configure("TNotebook", background=c["bg"], borderwidth=0)
        style.configure(
            "TNotebook.Tab", padding=(16, 8), font=("Segoe UI", 10),
            background=c["bg"], foreground=c["text_secondary"]
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", c["surface"])],
            foreground=[("selected", c["text"])],
        )

        style.configure("TButton", padding=8, font=("Segoe UI", 10),
                         background=c["surface_alt"], foreground=c["text"])
        style.map("TButton", background=[("active", c["border"])])

        style.configure(
            "Accent.TButton", padding=8, font=("Segoe UI", 10, "bold"),
            background=c["accent"], foreground=c["bg"] if self.theme_name == "light" else "#1A1A1A"
        )
        style.map("Accent.TButton", background=[("active", c["accent"])])

        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10),
                         fieldbackground=c["surface"], background=c["surface"], foreground=c["text"])
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                         background=c["surface_alt"], foreground=c["text_secondary"])
        style.map("Treeview", background=[("selected", c["accent_light"])],
                  foreground=[("selected", c["text"])])

        style.configure("TCombobox", fieldbackground=c["surface"], background=c["surface"],
                         foreground=c["text"], arrowcolor=c["text"], selectbackground=c["surface"],
                         selectforeground=c["text"])
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", c["surface"]), ("disabled", c["surface_alt"])],
            foreground=[("readonly", c["text"]), ("disabled", c["text_muted"])],
            selectbackground=[("readonly", c["surface"])],
            selectforeground=[("readonly", c["text"])],
            background=[("readonly", c["surface"])],
        )

        style.configure("TSpinbox", fieldbackground=c["surface"], background=c["surface"],
                         foreground=c["text"], arrowcolor=c["text"], insertcolor=c["text"])
        style.map("TSpinbox", fieldbackground=[("readonly", c["surface"])])

        style.configure("TEntry", fieldbackground=c["surface"], foreground=c["text"],
                         insertcolor=c["text"])
        style.map("TEntry", fieldbackground=[("disabled", c["surface_alt"]), ("focus", c["surface"])])

        style.configure("TScrollbar", background=c["surface_alt"], troughcolor=c["bg"],
                         arrowcolor=c["text_secondary"])

        self.option_add("*TCombobox*Listbox.background", c["surface"])
        self.option_add("*TCombobox*Listbox.foreground", c["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", c["accent_light"])
        self.option_add("*TCombobox*Listbox.selectForeground", c["text"])

    def _build_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Открыть последний месяц с расходами", command=self._show_latest_month)
        file_menu.add_command(label="Экспорт отчёта в файл...", command=self._export_report)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self._on_close)
        menubar.add_cascade(label="Файл", menu=file_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._show_about)
        help_menu.add_command(label="Справка", command=self._show_help)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.config(menu=menubar)

    def _header_icon_button(self, parent, symbol, tooltip_text, command):
        c = self.colors
        btn = tk.Canvas(parent, width=28, height=28, bg=c["bg"], highlightthickness=0, cursor="hand2")
        btn.pack(side="left", padx=3)

        circle = btn.create_oval(2, 2, 26, 26, outline=c["border"], width=1.5, fill=c["bg"])
        label = btn.create_text(14, 14, text=symbol, font=("Segoe UI", 11, "bold"), fill=c["text_secondary"])

        def _on_enter(event):
            btn.itemconfig(circle, fill=c["surface_alt"], outline=c["accent"])
            btn.itemconfig(label, fill=c["accent"])

        def _on_leave(event):
            btn.itemconfig(circle, fill=c["bg"], outline=c["border"])
            btn.itemconfig(label, fill=c["text_secondary"])

        btn.bind("<Enter>", _on_enter)
        btn.bind("<Leave>", _on_leave)
        btn.bind("<Button-1>", lambda e: command())
        return btn

    def _build_theme_switcher(self, parent):
        box = tk.Frame(parent, bg=self.colors["bg"])
        box.pack(side="right", anchor="n")

        for name in THEME_ORDER:
            if name == "custom":
                swatch = self.custom_accent
            else:
                swatch = THEME_SWATCH_COLOR[name]

            is_active = (self.theme_name == name)
            ring_color = self.colors["accent"] if is_active else self.colors["border"]

            btn = tk.Canvas(
                box, width=24, height=24, bg=self.colors["bg"], highlightthickness=0, cursor="hand2"
            )
            btn.pack(side="left", padx=3)
            btn.create_oval(2, 2, 22, 22, fill=swatch, outline=ring_color, width=2 if is_active else 1)
            btn.bind("<Button-1>", lambda e, n=name: self._on_theme_click(n))

    def _on_theme_click(self, name):
        if name == "custom":
            picked = colorchooser.askcolor(
                color=self.custom_accent, title="Выберите акцентный цвет темы"
            )
            if picked and picked[1]:
                self.custom_accent = picked[1]
                self.colors = build_custom_theme(self.custom_accent)
                self.theme_name = "custom"
                self._used_custom_theme = True
                self._build_ui()
            return

        self.theme_name = name
        self.colors = THEMES[name]
        self._build_ui()

    def _make_modal_dialog(self, title):
        c = self.colors
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=c["bg"])
        win.resizable(False, False)
        win.transient(self)

        def _close():
            try:
                win.grab_release()
            except tk.TclError:
                pass
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", _close)
        win.bind("<Escape>", lambda e: _close())
        win.grab_set()
        return win, _close

    def _card(self, parent, **kwargs):
        c = self.colors
        outer = tk.Frame(parent, bg=c["border"], **kwargs)
        inner = tk.Frame(outer, bg=c["surface"])
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        return outer, inner

    def _build_dashboard(self, parent):
        c = self.colors
        wrapper = tk.Frame(parent, bg=c["bg"], padx=20, pady=4)
        wrapper.pack(fill="x")

        dashboard_frame = tk.Frame(wrapper, bg=c["bg"])
        dashboard_frame.pack(fill="x")

        self._metric_cards = {}
        self._metric_labels = {}
        specs = [
            ("spent", "Потрачено за выбранный месяц"),
            ("limit", "Месячные лимиты (не расходы)"),
            ("over", "Категорий с перерасходом"),
        ]
        for i, (key, label) in enumerate(specs):
            outer, inner = self._card(dashboard_frame)
            outer.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            dashboard_frame.columnconfigure(i, weight=1)

            box = tk.Frame(inner, bg=c["surface"], padx=16, pady=12)
            box.pack(fill="both", expand=True)

            value_lbl = tk.Label(box, text="—", font=("Segoe UI", 20, "bold"),
                                  bg=c["surface"], fg=c["text"])
            value_lbl.pack(anchor="w")
            caption = tk.Label(
                box, text=label, font=("Segoe UI", 9),
                bg=c["surface"], fg=c["text_muted"], anchor="w", justify="left",
            )
            caption.pack(anchor="w", fill="x", pady=(2, 0))
            caption.bind("<Configure>", lambda e, w=caption: w.configure(wraplength=max(100, e.width)))
            self._metric_cards[key] = value_lbl
            self._metric_labels[key] = caption

    def _refresh_dashboard(self):
        if self._building_ui:
            return
        now = datetime.now()
        year, month = now.year, now.month
        active_tab = self._notebook.index(self._notebook.select())

        if active_tab == 0 and self._state["filter_all_time"]:
            # A single monthly limit cannot be compared with all-time expenses.
            spent = sum(row["amount"] for row in self.db.get_expenses())
            self._metric_cards["spent"].configure(text=format_money(spent))
            self._metric_labels["spent"].configure(text="Потрачено за всё время")
            self._metric_cards["limit"].configure(text="—")
            self._metric_labels["limit"].configure(text="Лимиты задаются на месяц")
            self._metric_cards["over"].configure(text="—", fg=self.colors["text_muted"])
            self._metric_labels["over"].configure(text="Для оценки перерасхода выберите месяц")
            return

        if active_tab == 0:
            year, month = self._expenses_period
        elif active_tab == 2:
            year, month = self._charts_period
        elif active_tab == 3 and hasattr(self, "_last_report"):
            year, month = self._last_report["year"], self._last_report["month"]

        summary = self.db.get_monthly_summary(year, month)
        spent = sum(row["total_spent"] or 0 for row in summary)
        limit = sum(row["monthly_limit"] or 0 for row in summary)
        over_count = sum(
            1 for row in summary
            if (row["monthly_limit"] or 0) > 0
            and (row["total_spent"] or 0) > row["monthly_limit"]
        )
        self._metric_cards["spent"].configure(text=format_money(spent))
        self._metric_labels["spent"].configure(
            text=f"Потрачено за {MONTH_NAMES_RU[month].lower()} {year}"
        )
        self._metric_cards["limit"].configure(text=format_money(limit))
        self._metric_labels["limit"].configure(text="Месячные лимиты (не расходы)")
        self._metric_cards["over"].configure(
            text=str(over_count),
            fg=self.colors["danger"] if over_count else self.colors["success"],
        )
        self._metric_labels["over"].configure(text="Категорий с перерасходом за этот месяц")

    def _build_expenses_tab(self):
        c = self.colors
        frame = tk.Frame(self.tab_expenses, bg=c["bg"], padx=16, pady=16)
        frame.pack(fill="both", expand=True)

        outer, inner = self._card(frame)
        outer.pack(fill="x", pady=(0, 12))
        form_inner = tk.Frame(inner, bg=c["surface"], padx=16, pady=14)
        form_inner.pack(fill="x")

        tk.Label(form_inner, text="Добавить расход", font=("Segoe UI", 11, "bold"),
                 bg=c["surface"], fg=c["text"]).grid(row=0, column=0, columnspan=5, sticky="w", pady=(0, 10))

        tk.Label(form_inner, text="Категория", font=("Segoe UI", 9), bg=c["surface"], fg=c["text_secondary"]).grid(
            row=1, column=0, padx=(0, 8), sticky="w"
        )
        self.expense_category_var = tk.StringVar(value=self._state["expense_category"] or "")
        self.expense_category_combo = ttk.Combobox(
            form_inner, textvariable=self.expense_category_var, state="readonly", width=22
        )
        self.expense_category_combo.grid(row=2, column=0, padx=(0, 8), sticky="w")

        tk.Label(form_inner, text="Сумма, ₽", font=("Segoe UI", 9), bg=c["surface"], fg=c["text_secondary"]).grid(
            row=1, column=1, padx=8, sticky="w"
        )
        self.expense_amount_var = tk.StringVar(value=self._state["expense_amount"])
        ttk.Entry(form_inner, textvariable=self.expense_amount_var, width=14).grid(
            row=2, column=1, padx=8, sticky="w"
        )

        tk.Label(form_inner, text="Дата (ГГГГ-ММ-ДД)", font=("Segoe UI", 9), bg=c["surface"], fg=c["text_secondary"]).grid(
            row=1, column=2, padx=8, sticky="w"
        )
        self.expense_date_var = tk.StringVar(value=self._state["expense_date"])
        ttk.Entry(form_inner, textvariable=self.expense_date_var, width=14).grid(
            row=2, column=2, padx=8, sticky="w"
        )

        tk.Label(form_inner, text="Комментарий", font=("Segoe UI", 9), bg=c["surface"], fg=c["text_secondary"]).grid(
            row=1, column=3, padx=8, sticky="w"
        )
        self.expense_comment_var = tk.StringVar(value=self._state["expense_comment"])
        ttk.Entry(form_inner, textvariable=self.expense_comment_var, width=22).grid(
            row=2, column=3, padx=8, sticky="we"
        )
        form_inner.columnconfigure(3, weight=1)

        ttk.Button(form_inner, text="+ Добавить расход", style="Accent.TButton", command=self._add_expense).grid(
            row=3, column=0, columnspan=4, pady=(12, 0), sticky="we"
        )

        filter_frame = tk.Frame(frame, bg=c["bg"])
        filter_frame.pack(fill="x", pady=(0, 8))

        tk.Label(filter_frame, text="Показать за месяц:", bg=c["bg"], fg=c["text"]).pack(side="left", padx=(0, 6))
        self.filter_year_var = tk.StringVar(value=self._state["filter_year"])
        self.filter_month_var = tk.StringVar(value=self._state["filter_month"])

        for variable, lower, upper, width in (
            (self.filter_year_var, 2000, 2100, 6),
            (self.filter_month_var, 1, 12, 4),
        ):
            field = ttk.Spinbox(filter_frame, from_=lower, to=upper, width=width, textvariable=variable)
            field.pack(side="left", padx=4)
            field.bind("<Return>", lambda e: self._refresh_expenses(all_time=False))
        self.show_month_button = ttk.Button(
            filter_frame, text="Показать", command=lambda: self._refresh_expenses(all_time=False)
        )
        self.show_month_button.pack(side="left", padx=10)
        self.show_all_button = ttk.Button(
            filter_frame, text="Показать все", command=lambda: self._refresh_expenses(all_time=True)
        )
        self.show_all_button.pack(side="left")
        ttk.Button(
            filter_frame, text="Удалить выбранный", command=self._delete_selected_expense
        ).pack(side="right")
        ttk.Button(
            filter_frame, text="Изменить выбранный", command=self._edit_selected_expense
        ).pack(side="right", padx=(0, 8))

        self.expenses_status_var = tk.StringVar()
        status_label = tk.Label(
            frame, textvariable=self.expenses_status_var, bg=c["bg"],
            fg=c["text_secondary"], font=("Segoe UI", 9), anchor="w", justify="left",
        )
        status_label.pack(fill="x", pady=(0, 6))
        status_label.bind("<Configure>", lambda e: status_label.configure(wraplength=max(120, e.width)))

        table_outer, table_inner = self._card(frame)
        self._expenses_table_outer = table_outer
        table_inner.columnconfigure(0, weight=1)
        table_inner.rowconfigure(0, weight=1)
        table_outer.pack(fill="both", expand=True)

        columns = ("id", "date", "category", "amount", "comment")
        self.expenses_tree = ttk.Treeview(table_inner, columns=columns, show="headings", height=13)
        headings = {"id": "№", "date": "Дата", "category": "Категория", "amount": "Сумма", "comment": "Комментарий"}
        widths = {"id": 45, "date": 110, "category": 180, "amount": 150, "comment": 260}
        for col in columns:
            self.expenses_tree.heading(col, text=headings[col])
            self.expenses_tree.column(
                col, width=widths[col], minwidth=widths[col],
                stretch=(col in ("category", "comment")),
                anchor="e" if col == "amount" else "w",
            )
        self.expenses_tree.grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
        self.expenses_vscroll = ttk.Scrollbar(
            table_inner, orient="vertical", command=self.expenses_tree.yview
        )
        self.expenses_vscroll.grid(row=0, column=1, sticky="ns")
        self.expenses_hscroll = ttk.Scrollbar(
            table_inner, orient="horizontal", command=self.expenses_tree.xview
        )
        self.expenses_hscroll.grid(row=1, column=0, sticky="ew")
        self.expenses_tree.configure(
            yscrollcommand=self.expenses_vscroll.set,
            xscrollcommand=self.expenses_hscroll.set,
        )
        self.expenses_tree.bind("<Double-1>", lambda e: self._edit_selected_expense())

    def _build_categories_tab(self):
        c = self.colors
        frame = tk.Frame(self.tab_categories, bg=c["bg"], padx=16, pady=16)
        frame.pack(fill="both", expand=True)

        outer, inner = self._card(frame)
        outer.pack(fill="x", pady=(0, 12))
        form_inner = tk.Frame(inner, bg=c["surface"], padx=16, pady=14)
        form_inner.pack(fill="x")

        tk.Label(form_inner, text="Добавить категорию", font=("Segoe UI", 11, "bold"),
                 bg=c["surface"], fg=c["text"]).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 10))

        tk.Label(form_inner, text="Название", font=("Segoe UI", 9), bg=c["surface"], fg=c["text_secondary"]).grid(
            row=1, column=0, padx=(0, 8), sticky="w"
        )
        self.category_name_var = tk.StringVar(value=self._state["category_name"])
        ttk.Entry(form_inner, textvariable=self.category_name_var, width=26).grid(
            row=2, column=0, padx=(0, 8), sticky="w"
        )

        tk.Label(form_inner, text="Лимит в месяц, ₽", font=("Segoe UI", 9), bg=c["surface"], fg=c["text_secondary"]).grid(
            row=1, column=1, padx=8, sticky="w"
        )
        self.category_limit_var = tk.StringVar(value=self._state["category_limit"])
        ttk.Entry(form_inner, textvariable=self.category_limit_var, width=16).grid(
            row=2, column=1, padx=8, sticky="w"
        )

        ttk.Button(form_inner, text="+ Добавить категорию", style="Accent.TButton", command=self._add_category).grid(
            row=3, column=0, columnspan=2, pady=(12, 0), sticky="we"
        )

        cards_wrap = tk.Frame(frame, bg=c["bg"])
        cards_wrap.pack(fill="both", expand=True)
        canvas = tk.Canvas(cards_wrap, bg=c["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(cards_wrap, orient="vertical", command=canvas.yview)
        self.categories_list_frame = tk.Frame(canvas, bg=c["bg"])

        self.categories_list_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        window_id = canvas.create_window((0, 0), window=self.categories_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        def _resize(event):
            canvas.itemconfig(window_id, width=event.width)

        canvas.bind("<Configure>", _resize)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._bind_mousewheel(canvas)

    def _bind_mousewheel(self, canvas):
        def _on_wheel(event):
            if event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")
            else:
                step = -1 if event.delta > 0 else 1
                canvas.yview_scroll(step, "units")

        def _bind_recursive(widget):

            widget.bind("<MouseWheel>", _on_wheel)
            widget.bind("<Button-4>", _on_wheel)
            widget.bind("<Button-5>", _on_wheel)
            for child in widget.winfo_children():
                _bind_recursive(child)

        canvas.bind("<MouseWheel>", _on_wheel)
        canvas.bind("<Button-4>", _on_wheel)
        canvas.bind("<Button-5>", _on_wheel)

        inner = canvas.nametowidget(canvas.itemcget(canvas.find_all()[0], "window"))

        def _rebind(event=None):
            _bind_recursive(inner)

        inner.bind("<Configure>", _rebind, add="+")
        _rebind()

    def _build_charts_tab(self):
        c = self.colors
        frame = tk.Frame(self.tab_charts, bg=c["bg"], padx=16, pady=16)
        frame.pack(fill="both", expand=True)

        controls = tk.Frame(frame, bg=c["bg"])
        controls.pack(fill="x", pady=(0, 12))

        tk.Label(controls, text="Год", bg=c["bg"], fg=c["text"]).pack(side="left")
        self.charts_year_var = tk.StringVar(value=self._state["charts_year"])
        ttk.Spinbox(controls, from_=2000, to=2100, width=6, textvariable=self.charts_year_var).pack(
            side="left", padx=(6, 14)
        )

        tk.Label(controls, text="Месяц", bg=c["bg"], fg=c["text"]).pack(side="left")
        self.charts_month_var = tk.StringVar(value=self._state["charts_month"])
        ttk.Spinbox(controls, from_=1, to=12, width=4, textvariable=self.charts_month_var).pack(
            side="left", padx=6
        )

        ttk.Button(controls, text="Обновить", style="Accent.TButton", command=self._refresh_charts).pack(
            side="left", padx=12
        )

        grid = tk.Frame(frame, bg=c["bg"])
        grid.pack(fill="both", expand=True)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        grid.rowconfigure(1, weight=1)

        pie_outer, pie_inner = self._card(grid)
        pie_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        tk.Label(pie_inner, text="Расходы по категориям", font=("Segoe UI", 10, "bold"),
                 bg=c["surface"], fg=c["text"]).pack(anchor="w", padx=12, pady=(10, 4))
        self.pie_canvas = tk.Canvas(pie_inner, bg=c["surface"], highlightthickness=0, height=220)
        self.pie_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        bar_outer, bar_inner = self._card(grid)
        bar_outer.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 8))
        tk.Label(bar_inner, text="Потрачено / лимит", font=("Segoe UI", 10, "bold"),
                 bg=c["surface"], fg=c["text"]).pack(anchor="w", padx=12, pady=(10, 4))
        self.bar_canvas = tk.Canvas(bar_inner, bg=c["surface"], highlightthickness=0, height=220)
        self.bar_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        line_outer, line_inner = self._card(grid)
        line_outer.grid(row=1, column=0, columnspan=2, sticky="nsew")
        tk.Label(line_inner, text="Динамика расходов по дням", font=("Segoe UI", 10, "bold"),
                 bg=c["surface"], fg=c["text"]).pack(anchor="w", padx=12, pady=(10, 4))
        self.line_canvas = tk.Canvas(line_inner, bg=c["surface"], highlightthickness=0, height=200)
        self.line_canvas.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        for canvas in (self.pie_canvas, self.bar_canvas, self.line_canvas):
            canvas.bind("<Configure>", lambda e: self._refresh_charts(show_errors=False, apply_period=False))

    def _refresh_charts(self, show_errors=True, apply_period=True):
        period = self._read_period("charts", show_errors=show_errors) if apply_period else self._charts_period
        if period is None:
            return
        year, month = period
        summary = self.db.get_monthly_summary(year, month)
        self._charts_period = period

        pie_data = [{"label": row["category_name"], "value": row["total_spent"] or 0} for row in summary]
        bar_data = [
            {"label": row["category_name"], "spent": row["total_spent"] or 0, "limit": row["monthly_limit"] or 0}
            for row in summary
        ]
        daily = self.db.get_daily_totals(year, month)

        pw = max(self.pie_canvas.winfo_width(), 320)
        ph = max(self.pie_canvas.winfo_height(), 220)
        draw_pie_chart(self.pie_canvas, pie_data, pw, ph, self.colors)

        bw = max(self.bar_canvas.winfo_width(), 320)
        bh = max(self.bar_canvas.winfo_height(), 220)
        draw_bar_chart(self.bar_canvas, bar_data, bw, bh, self.colors)

        lw = max(self.line_canvas.winfo_width(), 640)
        lh = max(self.line_canvas.winfo_height(), 200)
        draw_line_chart(self.line_canvas, daily, lw, lh, self.colors)
        self._refresh_dashboard()

    def _build_achievements_tab(self):
        c = self.colors
        frame = tk.Frame(self.tab_achievements, bg=c["bg"], padx=16, pady=16)
        frame.pack(fill="both", expand=True)

        top = tk.Frame(frame, bg=c["bg"])
        top.pack(fill="both", expand=True)
        top.columnconfigure(0, weight=3)
        top.columnconfigure(1, weight=2)
        top.rowconfigure(0, weight=1)

        badges_outer, badges_inner = self._card(top)
        badges_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        badges_box = tk.Frame(badges_inner, bg=c["surface"], padx=14, pady=14)
        badges_box.pack(fill="both", expand=True)
        tk.Label(badges_box, text="Достижения", font=("Segoe UI", 12, "bold"),
                 bg=c["surface"], fg=c["text"]).pack(anchor="w", pady=(0, 10))

        badges_canvas = tk.Canvas(badges_box, bg=c["surface"], highlightthickness=0)
        badges_scroll = ttk.Scrollbar(badges_box, orient="vertical", command=badges_canvas.yview)
        self.achievements_list_frame = tk.Frame(badges_canvas, bg=c["surface"])
        self.achievements_list_frame.bind(
            "<Configure>", lambda e: badges_canvas.configure(scrollregion=badges_canvas.bbox("all"))
        )
        awindow = badges_canvas.create_window((0, 0), window=self.achievements_list_frame, anchor="nw")
        badges_canvas.configure(yscrollcommand=badges_scroll.set)
        badges_canvas.bind("<Configure>", lambda e: badges_canvas.itemconfig(awindow, width=e.width))
        badges_canvas.pack(side="left", fill="both", expand=True)
        badges_scroll.pack(side="right", fill="y")
        self._bind_mousewheel(badges_canvas)

        custom_outer, custom_inner = self._card(top)
        custom_outer.grid(row=0, column=1, sticky="nsew")
        self._build_mascot_customizer(custom_inner)

    def _build_mascot_customizer(self, parent):
        c = self.colors
        box = tk.Frame(parent, bg=c["surface"], padx=14, pady=14)
        box.pack(fill="both", expand=True)
        tk.Label(box, text="Гардероб монеты", font=("Segoe UI", 12, "bold"),
                 bg=c["surface"], fg=c["text"]).pack(anchor="w", pady=(0, 10))

        groups = [
            ("hat", "Шляпа", OUTFIT_CATALOG["hats"]),
            ("clothes", "Одежда", OUTFIT_CATALOG["clothes"]),
            ("accessory", "Аксессуар", OUTFIT_CATALOG["accessories"]),
        ]

        self._outfit_vars = {}
        for key, label, options in groups:
            tk.Label(box, text=label, font=("Segoe UI", 9, "bold"),
                     bg=c["surface"], fg=c["text_secondary"]).pack(anchor="w", pady=(8, 2))
            var = tk.StringVar(value=self.mascot_outfit.get(key, "none"))
            self._outfit_vars[key] = var
            combo = ttk.Combobox(
                box, textvariable=var, state="readonly", width=24,
                values=[opt["label"] for opt in options]
            )
            id_by_label = {opt["label"]: opt["id"] for opt in options}
            label_by_id = {opt["id"]: opt["label"] for opt in options}
            none_label = label_by_id.get("none", options[0]["label"])
            combo.set(label_by_id.get(self.mascot_outfit.get(key, "none"), none_label))
            combo.bind(
                "<<ComboboxSelected>>",
                lambda e, k=key, mapping=id_by_label, v=var: self._on_outfit_change(k, mapping[v.get()])
            )
            combo.pack(anchor="w", fill="x")

    def _on_outfit_change(self, key, value_id):
        self.mascot_outfit[key] = value_id
        if hasattr(self, "mascot_panel"):
            self.mascot_panel.refresh_outfit()
        self._refresh_achievements()

    def _refresh_achievements(self):
        if not hasattr(self, "achievements_list_frame"):
            return
        c = self.colors
        for widget in self.achievements_list_frame.winfo_children():
            widget.destroy()

        unlocked = check_achievements(
            self.db, used_custom_theme=self._used_custom_theme, mascot_outfit=self.mascot_outfit
        )

        for ach in ACHIEVEMENTS:
            is_unlocked = ach["id"] in unlocked
            row = tk.Frame(self.achievements_list_frame, bg=c["surface"])
            row.pack(fill="x", pady=3)

            icon_fg = c["text"] if is_unlocked else c["text_muted"]
            icon_text = ach["icon"] if is_unlocked else "🔒"
            tk.Label(row, text=icon_text, font=("Segoe UI Emoji", 16), bg=c["surface"], fg=icon_fg).pack(
                side="left", padx=(4, 10)
            )

            text_box = tk.Frame(row, bg=c["surface"])
            text_box.pack(side="left", fill="x", expand=True)
            title_fg = c["text"] if is_unlocked else c["text_muted"]
            tk.Label(text_box, text=ach["title"], font=("Segoe UI", 10, "bold"),
                     bg=c["surface"], fg=title_fg, anchor="w").pack(anchor="w")
            tk.Label(text_box, text=ach["description"], font=("Segoe UI", 9),
                     bg=c["surface"], fg=c["text_muted"], anchor="w", wraplength=260, justify="left").pack(anchor="w")

    def _build_report_tab(self):
        c = self.colors
        frame = tk.Frame(self.tab_report, bg=c["bg"], padx=16, pady=16)
        frame.pack(fill="both", expand=True)

        controls = tk.Frame(frame, bg=c["bg"])
        controls.pack(fill="x", pady=(0, 12))

        tk.Label(controls, text="Год", bg=c["bg"], fg=c["text"]).pack(side="left")
        self.report_year_var = tk.StringVar(value=self._state["report_year"])
        ttk.Spinbox(controls, from_=2000, to=2100, width=6, textvariable=self.report_year_var).pack(
            side="left", padx=(6, 14)
        )

        tk.Label(controls, text="Месяц", bg=c["bg"], fg=c["text"]).pack(side="left")
        self.report_month_var = tk.StringVar(value=self._state["report_month"])
        ttk.Spinbox(controls, from_=1, to=12, width=4, textvariable=self.report_month_var).pack(
            side="left", padx=6
        )

        ttk.Button(controls, text="Сформировать отчёт", style="Accent.TButton", command=self._generate_report).pack(
            side="left", padx=12
        )
        ttk.Button(controls, text="Сохранить в файл...", command=self._export_report).pack(side="left")

        report_options = tk.Frame(frame, bg=c["bg"])
        report_options.pack(fill="x", pady=(0, 8))
        self.report_include_empty_var = tk.BooleanVar(value=self._state["report_include_empty"])
        self.report_empty_check = ttk.Checkbutton(
            report_options, text="Показать категории без расходов",
            variable=self.report_include_empty_var, command=self._generate_report,
        )
        self.report_empty_check.pack(anchor="w")
        tk.Label(
            report_options, text="Лимит — плановая сумма на месяц, а не расход.",
            bg=c["bg"], fg=c["text_secondary"], font=("Segoe UI", 9), anchor="w",
        ).pack(anchor="w", pady=(3, 0))

        body = tk.Frame(frame, bg=c["bg"])
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=0, minsize=282)
        body.rowconfigure(0, weight=1)

        text_outer, text_inner = self._card(body)
        text_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        text_inner.columnconfigure(0, weight=1)
        text_inner.rowconfigure(0, weight=1)
        self.report_text = tk.Text(
            text_inner, wrap="none", font="TkFixedFont", width=1, height=1,
            bg=c["surface"],
            fg=c["text"], relief="flat", padx=12, pady=12, borderwidth=0,
            insertbackground=c["text"]
        )
        self.report_text.grid(row=0, column=0, sticky="nsew")
        report_vscroll = ttk.Scrollbar(
            text_inner, orient="vertical", command=self.report_text.yview
        )
        report_vscroll.grid(row=0, column=1, sticky="ns")
        report_hscroll = ttk.Scrollbar(
            text_inner, orient="horizontal", command=self.report_text.xview
        )
        report_hscroll.grid(row=1, column=0, sticky="ew")
        self.report_text.configure(
            yscrollcommand=report_vscroll.set,
            xscrollcommand=report_hscroll.set,
            state="disabled"
        )

        mascot_outer, mascot_inner = self._card(body, width=282, height=1)
        mascot_outer.pack_propagate(False)
        mascot_outer.grid(row=0, column=1, sticky="nsew")
        mascot_box = tk.Frame(mascot_inner, bg=c["surface"], padx=10, pady=12)
        mascot_box.pack(fill="both", expand=True)
        tk.Label(mascot_box, text="Твой бюджет-компаньон", font=("Segoe UI", 9, "bold"),
                 bg=c["surface"], fg=c["text_muted"]).pack(anchor="w", padx=4, pady=(0, 4))
        self.mascot_panel = MascotPanel(
            mascot_box, c, outfit=self.mascot_outfit, get_outfit=lambda: self.mascot_outfit
        )
        self.mascot_panel.pack(fill="both", expand=True)

    def _refresh_categories(self):
        c = self.colors
        categories = self.db.get_categories()

        for widget in self.categories_list_frame.winfo_children():
            widget.destroy()

        now = datetime.now()
        summary_by_id = {row["category_id"]: row for row in self.db.get_monthly_summary(now.year, now.month)}

        for cat in categories:
            self._build_category_card(self.categories_list_frame, cat, summary_by_id.get(cat["id"]))

        names = [cat["name"] for cat in categories]
        self.expense_category_combo["values"] = names
        if self.expense_category_var.get() not in names:
            self.expense_category_var.set(names[0] if names else "")

        self._category_name_to_id = {cat["name"]: cat["id"] for cat in categories}
        self._refresh_saved_report()

    def _build_category_card(self, parent, cat, summary_row):
        c = self.colors
        limit = cat["monthly_limit"] or 0
        spent = (summary_row["total_spent"] if summary_row else 0) or 0

        if limit > 0 and spent > limit:
            badge_text, badge_fg, badge_bg = "превышен", c["danger"], c["danger_bg"]
        elif limit > 0 and spent >= 0.8 * limit:
            badge_text, badge_fg, badge_bg = "близко к лимиту", c["warning"], c["warning_bg"]
        elif limit > 0:
            badge_text, badge_fg, badge_bg = "в норме", c["success"], c["success_bg"]
        else:
            badge_text, badge_fg, badge_bg = "без лимита", c["text_muted"], c["surface_alt"]

        outer, inner = self._card(parent)
        outer.pack(fill="x", pady=4)
        row = tk.Frame(inner, bg=c["surface"], padx=14, pady=10)
        row.pack(fill="x")
        row.columnconfigure(1, weight=1)

        icon = icon_for_category(cat["name"])
        tk.Label(row, text=icon, font=("Segoe UI Emoji", 16), bg=c["surface"]).grid(
            row=0, column=0, rowspan=2, padx=(0, 12)
        )

        tk.Label(row, text=cat["name"], font=("Segoe UI", 10, "bold"),
                 bg=c["surface"], fg=c["text"], anchor="w").grid(row=0, column=1, sticky="w")

        detail = (f"Потрачено: {format_money(spent)} · Лимит/мес.: {format_money(limit)}"
                  if limit > 0 else f"Потрачено: {format_money(spent)} · Без лимита")
        tk.Label(row, text=detail, font=("Segoe UI", 9),
                 bg=c["surface"], fg=c["text_muted"], anchor="w").grid(row=1, column=1, sticky="w")

        tk.Label(row, text=badge_text, font=("Segoe UI", 8, "bold"), bg=badge_bg, fg=badge_fg,
                 padx=8, pady=3).grid(row=0, column=2, rowspan=2, padx=(10, 10))

        ttk.Button(row, text="✎", width=3, command=lambda c=cat: self._edit_category(c)).grid(
            row=0, column=3, rowspan=2, padx=(0, 4)
        )
        ttk.Button(row, text="✕", width=3, command=lambda cid=cat["id"]: self._delete_category(cid)).grid(
            row=0, column=4, rowspan=2
        )

    def _add_category(self):
        name = self.category_name_var.get().strip()
        limit_raw = self.category_limit_var.get().strip().replace(",", ".")

        if not name:
            messagebox.showwarning(APP_TITLE, "Введите название категории.")
            return
        try:
            limit = float(limit_raw) if limit_raw else 0.0
            if not math.isfinite(limit) or not 0 <= limit <= 1e12:
                raise ValueError
        except ValueError:
            messagebox.showwarning(APP_TITLE, "Лимит должен быть числом от 0 до 1 трлн.")
            return

        try:
            self.db.add_category(name, limit)
        except Exception as exc:
            messagebox.showerror(APP_TITLE, f"Не удалось добавить категорию:\n{exc}")
            return

        self.category_name_var.set("")
        self.category_limit_var.set("0")
        self._refresh_categories()
        self._refresh_dashboard()
        self._refresh_charts(show_errors=False, apply_period=False)
        self._refresh_achievements()

    def _edit_category(self, cat):
        c = self.colors
        win, _close = self._make_modal_dialog("Изменить категорию")

        box = tk.Frame(win, bg=c["bg"], padx=20, pady=16)
        box.pack(fill="both", expand=True)

        tk.Label(box, text="Название", font=("Segoe UI", 9), bg=c["bg"], fg=c["text_secondary"]).grid(
            row=0, column=0, sticky="w", pady=(0, 2)
        )
        name_var = tk.StringVar(value=cat["name"])
        ttk.Entry(box, textvariable=name_var, width=28).grid(row=1, column=0, sticky="we", pady=(0, 10))

        tk.Label(box, text="Лимит в месяц, ₽", font=("Segoe UI", 9), bg=c["bg"], fg=c["text_secondary"]).grid(
            row=2, column=0, sticky="w", pady=(0, 2)
        )
        limit_var = tk.StringVar(value=str(cat["monthly_limit"] or 0))
        ttk.Entry(box, textvariable=limit_var, width=28).grid(row=3, column=0, sticky="we", pady=(0, 14))

        def _save():
            name = name_var.get().strip()
            limit_raw = limit_var.get().strip().replace(",", ".")
            if not name:
                messagebox.showwarning(APP_TITLE, "Введите название категории.")
                return
            try:
                limit = float(limit_raw) if limit_raw else 0.0
                if not math.isfinite(limit) or not 0 <= limit <= 1e12:
                    raise ValueError
            except ValueError:
                messagebox.showwarning(APP_TITLE, "Лимит должен быть числом от 0 до 1 трлн.")
                return
            try:
                self.db.update_category(cat["id"], name, limit)
            except Exception as exc:
                messagebox.showerror(APP_TITLE, f"Не удалось изменить категорию: {exc}")
                return
            _close()
            self._refresh_categories()
            self._refresh_expenses()
            self._refresh_dashboard()
            self._refresh_charts(show_errors=False, apply_period=False)
            self._refresh_achievements()

        btn_row = tk.Frame(box, bg=c["bg"])
        btn_row.grid(row=4, column=0, sticky="we")
        ttk.Button(btn_row, text="Отмена", command=_close).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="Сохранить", style="Accent.TButton", command=_save).pack(side="right")

        box.columnconfigure(0, weight=1)
        win.update_idletasks()
        px, py = self.winfo_rootx(), self.winfo_rooty()
        pw, ph = self.winfo_width(), self.winfo_height()
        w, h = win.winfo_width(), win.winfo_height()
        win.geometry(f"+{px + (pw - w) // 2}+{py + (ph - h) // 2}")

    def _delete_category(self, category_id):
        if messagebox.askyesno(APP_TITLE, "Удалить категорию? Связанные расходы также будут удалены."):
            self.db.delete_category(category_id)
            self._refresh_categories()
            self._refresh_expenses()
            self._refresh_dashboard()
            self._refresh_charts(show_errors=False, apply_period=False)
            self._refresh_achievements()

    def _add_expense(self):
        category_name = self.expense_category_var.get()
        amount_raw = self.expense_amount_var.get().strip().replace(",", ".")
        date_raw = self.expense_date_var.get().strip()
        comment = self.expense_comment_var.get().strip()

        if not category_name:
            messagebox.showwarning(APP_TITLE, "Выберите категорию.")
            return
        if category_name not in self._category_name_to_id:
            messagebox.showwarning(APP_TITLE, "Неизвестная категория.")
            return

        try:
            amount = float(amount_raw)
            if not math.isfinite(amount) or not 0 < amount <= 1e12:
                raise ValueError
        except ValueError:
            messagebox.showwarning(APP_TITLE, "Сумма должна быть положительным числом.")
            return

        try:
            self.db._validate_expense(amount, date_raw)
        except ValueError:
            messagebox.showwarning(APP_TITLE, "Дата должна быть в формате ГГГГ-ММ-ДД.")
            return

        category_id = self._category_name_to_id[category_name]
        expense_id = self.db.add_expense(category_id, amount, date_raw, comment)

        self.expense_amount_var.set("")
        self.expense_comment_var.set("")
        self._show_saved_expense(expense_id)
        self._refresh_categories()
        self._refresh_dashboard()
        self._refresh_charts(show_errors=False, apply_period=False)
        self._refresh_achievements()
        expense_year, expense_month = map(int, date_raw.split("-")[:2])
        self._maybe_notify_for_category(category_id, expense_year, expense_month)

    def _maybe_notify_for_category(self, category_id, year=None, month=None):
        now = datetime.now()
        year = now.year if year is None else year
        month = now.month if month is None else month
        summary = self.db.get_monthly_summary(year, month)
        row = next((r for r in summary if r["category_id"] == category_id), None)
        if not row:
            return

        mood = mood_for_summary_row(row)

        if mood == "over":
            notes = generate_notifications([row])
            message = clean_notification(notes[0]) if notes else None
            CoinMascot(self, outfit=self.mascot_outfit, mood="over", message=message)
        elif mood == "warning":
            CoinMascot(self, outfit=self.mascot_outfit, mood="warning", message="Близко к лимиту — притормози.")
        else:
            CoinMascot(self, outfit=self.mascot_outfit, mood="normal", message="Расход записан. Так держать!")

        self._refresh_achievements()

    def _refresh_expenses(self, all_time=None, show_errors=True):
        explicit_filter = all_time is not None
        if all_time is None:
            all_time = self._state["filter_all_time"]
        if all_time:
            expenses = self.db.get_expenses()
            period_title = "Все расходы за всё время"
        else:
            # Refresh the applied period, not text that is still being edited.
            period = (self._read_period("filter", show_errors=show_errors)
                      if explicit_filter else self._expenses_period)
            if period is None:
                return False
            year, month = period
            expenses = self.db.get_expenses(year, month)
            self._expenses_period = period
            period_title = f"{MONTH_NAMES_RU[month]} {year}"

        # Only replace the view after the input and database query succeed.
        self._state["filter_all_time"] = all_time
        for row in self.expenses_tree.get_children():
            self.expenses_tree.delete(row)
        for exp in expenses:
            self.expenses_tree.insert(
                "", "end", iid=str(exp["id"]),
                values=(exp["id"], exp["date"], exp["category_name"],
                        format_money(exp["amount"]), exp["comment"] or ""),
            )
        self.expenses_tree.yview_moveto(0)
        self.expenses_tree.xview_moveto(0)

        if expenses:
            total = sum(exp["amount"] for exp in expenses)
            message = f"{period_title} · Записей: {len(expenses)} · Потрачено: {format_money(total)}"
        elif all_time:
            message = "Расходов пока нет. Добавьте первую запись через форму выше."
        else:
            message = (f"{period_title}: расходов нет. Записи других месяцев сохранены. "
                       "Выберите другой месяц или нажмите «Показать все».")
        self.expenses_status_var.set(message)
        self.show_month_button.configure(style="TButton" if all_time else "Accent.TButton")
        self.show_all_button.configure(style="Accent.TButton" if all_time else "TButton")
        self._refresh_dashboard()
        return True

    def _show_saved_expense(self, expense_id):
        """Keep a newly saved or moved expense visible in the active list."""
        expense = self.db.get_expense_by_id(expense_id)
        if expense is None:
            return
        all_time = self._state["filter_all_time"]
        if not all_time:
            year, month = map(int, expense["date"].split("-")[:2])
            if 2000 <= year <= 2100:
                self.filter_year_var.set(year)
                self.filter_month_var.set(month)
            else:
                # The date validator also accepts dates outside the filter's range.
                all_time = True
        if not self._refresh_expenses(all_time=all_time):
            return
        item = str(expense_id)
        self.expenses_tree.selection_set(item)
        self.expenses_tree.focus(item)
        self.expenses_tree.see(item)

    def _delete_selected_expense(self):
        selection = self.expenses_tree.selection()
        if not selection:
            messagebox.showinfo(APP_TITLE, "Выберите расход для удаления.")
            return
        expense_id = int(selection[0])
        if messagebox.askyesno(APP_TITLE, "Удалить выбранный расход?"):
            self.db.delete_expense(expense_id)
            self._refresh_expenses()
            self._refresh_categories()
            self._refresh_dashboard()
            self._refresh_charts(show_errors=False, apply_period=False)
            self._refresh_achievements()

    def _edit_selected_expense(self):
        selection = self.expenses_tree.selection()
        if not selection:
            messagebox.showinfo(APP_TITLE, "Выберите расход для изменения.")
            return
        expense_id = int(selection[0])
        expense = self.db.get_expense_by_id(expense_id)
        if not expense:
            return

        c = self.colors
        win, _close = self._make_modal_dialog("Изменить расход")

        box = tk.Frame(win, bg=c["bg"], padx=20, pady=16)
        box.pack(fill="both", expand=True)

        tk.Label(box, text="Категория", font=("Segoe UI", 9), bg=c["bg"], fg=c["text_secondary"]).grid(
            row=0, column=0, sticky="w", pady=(0, 2)
        )
        categories = self.db.get_categories()
        names = [cat["name"] for cat in categories]
        name_to_id = {cat["name"]: cat["id"] for cat in categories}
        cat_var = tk.StringVar(value=expense["category_name"])
        ttk.Combobox(box, textvariable=cat_var, state="readonly", values=names, width=26).grid(
            row=1, column=0, sticky="we", pady=(0, 10)
        )

        tk.Label(box, text="Сумма, ₽", font=("Segoe UI", 9), bg=c["bg"], fg=c["text_secondary"]).grid(
            row=2, column=0, sticky="w", pady=(0, 2)
        )
        amount_var = tk.StringVar(value=str(expense["amount"]))
        ttk.Entry(box, textvariable=amount_var, width=26).grid(row=3, column=0, sticky="we", pady=(0, 10))

        tk.Label(box, text="Дата (ГГГГ-ММ-ДД)", font=("Segoe UI", 9), bg=c["bg"], fg=c["text_secondary"]).grid(
            row=4, column=0, sticky="w", pady=(0, 2)
        )
        date_var = tk.StringVar(value=expense["date"])
        ttk.Entry(box, textvariable=date_var, width=26).grid(row=5, column=0, sticky="we", pady=(0, 10))

        tk.Label(box, text="Комментарий", font=("Segoe UI", 9), bg=c["bg"], fg=c["text_secondary"]).grid(
            row=6, column=0, sticky="w", pady=(0, 2)
        )
        comment_var = tk.StringVar(value=expense["comment"] or "")
        ttk.Entry(box, textvariable=comment_var, width=26).grid(row=7, column=0, sticky="we", pady=(0, 14))

        def _save():
            cat_name = cat_var.get()
            if cat_name not in name_to_id:
                messagebox.showwarning(APP_TITLE, "Выберите категорию.")
                return
            try:
                amount = float(amount_var.get().strip().replace(",", "."))
                if not math.isfinite(amount) or not 0 < amount <= 1e12:
                    raise ValueError
            except ValueError:
                messagebox.showwarning(APP_TITLE, "Сумма должна быть положительным числом.")
                return
            try:
                self.db._validate_expense(amount, date_var.get().strip())
            except ValueError:
                messagebox.showwarning(APP_TITLE, "Дата должна быть в формате ГГГГ-ММ-ДД.")
                return

            self.db.update_expense(
                expense_id, name_to_id[cat_name], amount, date_var.get().strip(), comment_var.get().strip()
            )
            _close()
            self._show_saved_expense(expense_id)
            self._refresh_categories()
            self._refresh_dashboard()
            self._refresh_charts(show_errors=False, apply_period=False)
            self._refresh_achievements()

        btn_row = tk.Frame(box, bg=c["bg"])
        btn_row.grid(row=8, column=0, sticky="we")
        ttk.Button(btn_row, text="Отмена", command=_close).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="Сохранить", style="Accent.TButton", command=_save).pack(side="right")

        box.columnconfigure(0, weight=1)
        win.update_idletasks()
        px, py = self.winfo_rootx(), self.winfo_rooty()
        pw, ph = self.winfo_width(), self.winfo_height()
        w, h = win.winfo_width(), win.winfo_height()
        win.geometry(f"+{px + (pw - w) // 2}+{py + (ph - h) // 2}")

    def _generate_report(self):
        period = self._read_period("report")
        if period is None:
            return None
        year, month = period
        include_empty = self.report_include_empty_var.get()
        self._state["report_include_empty"] = include_empty
        report = build_monthly_report(self.db, year, month, include_empty=include_empty)
        self._display_report(report)
        self._refresh_achievements()
        return report

    def _display_report(self, report):
        self.report_text.configure(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", report["text"])
        self.report_text.configure(state="disabled")
        self.report_text.yview_moveto(0)
        self.report_text.xview_moveto(0)

        self._last_report = report
        self._update_mascot_for_report(report)
        self._refresh_dashboard()

    def _refresh_saved_report(self):
        if self._building_ui or not hasattr(self, "_last_report"):
            return
        report = build_monthly_report(
            self.db, self._last_report["year"], self._last_report["month"],
            include_empty=self.report_include_empty_var.get(),
        )
        self._display_report(report)

    def _update_mascot_for_report(self, report):
        summary_rows = self.db.get_monthly_summary(
            report["year"], report["month"]
        )
        limited_rows = [r for r in summary_rows if (r["monthly_limit"] or 0) > 0]

        if not limited_rows:
            mood = "normal"
        elif any((r["total_spent"] or 0) > (r["monthly_limit"] or 0) for r in limited_rows):
            mood = "over"
        elif any((r["total_spent"] or 0) >= 0.8 * (r["monthly_limit"] or 0) for r in limited_rows):
            mood = "warning"
        else:
            mood = "normal"

        if report["notifications"]:
            message = clean_notification(report["notifications"][0])
        else:
            message = "Пока нечего сказать — добавь расходы за этот месяц."

        self.mascot_panel.update_state(mood, message)

    def _export_report(self):
        report = self._generate_report()
        if report is None:
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить отчёт",
            defaultextension=".txt",
            filetypes=[("Текстовый файл", "*.txt")],
            initialfile=f"report_{report['year']}_{report['month']:02d}.txt",
        )
        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(report["text"])
            Toast(self, self.colors, "Готово", f"Отчёт сохранён: {os.path.basename(path)}", kind="success")
        except Exception as exc:
            messagebox.showerror(APP_TITLE, f"Не удалось сохранить файл:\n{exc}")

    def _show_about(self):
        messagebox.showinfo(
            APP_TITLE,
            f"{APP_TITLE} v{APP_VERSION}\n\n"
            "Курсовой проект по дисциплине «Основы программирования».\n"
            "Учёт расходов по категориям, ежемесячные отчёты и "
            "персонализированные уведомления о превышении лимитов.\n\n"
            "Реализовано на Python (tkinter, SQLite).",
        )

    def _show_help(self):
        help_text = (
            "СПРАВКА ПО РАБОТЕ С ПРОГРАММОЙ\n\n"
            "1. Кружки в правом верхнем углу окна переключают цветовую "
            "тему приложения: светлая, тёмная или "
            "своя (открывает палитру выбора цвета).\n\n"
            "2. Вкладка «Категории»:\n"
            "   - добавьте категории расходов и укажите месячный лимит;\n"
            "   - карточка категории показывает текущий статус "
            "(в норме / близко к лимиту / превышен);\n"
            "   - для удаления нажмите ✕ на карточке категории.\n\n"
            "3. Вкладка «Расходы»:\n"
            "   - выберите категорию, укажите сумму, дату и комментарий;\n"
            "   - нажмите «+ Добавить»; при превышении лимита появится "
            "всплывающее уведомление в углу окна;\n"
            "   - «Показать» выбирает указанный месяц; «Показать все» открывает всю историю;\n"
            "   - под фильтром видны период, число записей и сумма; если расходов нет, появится пояснение;\n"
            "   - длинный список прокручивается колесом мыши или полосой справа;\n"
            "   - после добавления или изменения записи открывается месяц её даты.\n\n"
            "Кнопка «Месяц с данными» открывает последний месяц, в котором "
            "есть расходы, и выбирает его для графиков и отчёта.\n\n"
            "4. Вкладка «Дашборд»:\n"
            "   - круговая диаграмма расходов по категориям;\n"
            "   - столбчатая диаграмма «потрачено / лимит»;\n"
            "   - график динамики расходов по дням месяца.\n\n"
            "5. Вкладка «Отчёт»:\n"
            "   - выберите год и месяц, нажмите «Сформировать отчёт»;\n"
            "   - по умолчанию показаны только категории с расходами; пустые категории можно включить флажком;\n"
            "   - лимит — запланированная сумма на месяц, а не расход;\n"
            "   - справа отображается уведомление о состоянии бюджета;\n"
            "   - отчёт можно сохранить в текстовый файл кнопкой "
            "«Сохранить в файл...».\n"
        )
        win = tk.Toplevel(self)
        win.title("Справка")
        win.geometry("560x480")
        win.configure(bg=self.colors["bg"])
        text_widget = tk.Text(
            win, wrap="word", font=("Segoe UI", 10), bg=self.colors["surface"],
            fg=self.colors["text"], relief="flat", padx=14, pady=14
        )
        text_widget.insert("1.0", help_text)
        text_widget.configure(state="disabled")
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)

    def _on_close(self):
        self.db.close()
        self.destroy()

def main():
    app = ExpenseTrackerApp()
    app.mainloop()

if __name__ == "__main__":
    main()

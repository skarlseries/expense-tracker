import math
import random
import tkinter as tk

MASCOT_COLORS = {
    "coin_fill": "#FAC775",
    "coin_fill_warning": "#F7C9A6",
    "coin_fill_over": "#F0997B",
    "coin_edge": "#BA7517",
    "face": "#5B3A0A",
    "bubble_bg": "#FFFDF7",
    "bubble_border": "#BA7517",
    "bubble_text": "#3A2A0F",
}

OUTFIT_CATALOG = {
    "hats": [
        {"id": "none", "label": "Без шляпы"},
        {"id": "top_hat", "label": "Цилиндр"},
        {"id": "crown", "label": "Корона"},
        {"id": "cap", "label": "Бандана"},
        {"id": "party", "label": "Колпак"},
        {"id": "beanie", "label": "Шапка"},
        {"id": "graduate", "label": "Академическая шапочка"},
        {"id": "santa", "label": "Колпак Санты"},
        {"id": "beret", "label": "Берет"},
    ],
    "clothes": [
        {"id": "none", "label": "Без одежды"},
        {"id": "fur_coat", "label": "Шуба"},
        {"id": "cape", "label": "Плащ"},
        {"id": "bowtie", "label": "Бабочка"},
        {"id": "scarf", "label": "Шарф"},
        {"id": "tie", "label": "Галстук"},
        {"id": "necklace", "label": "Ожерелье"},
    ],
    "accessories": [
        {"id": "none", "label": "Без аксессуара"},
        {"id": "glasses", "label": "Очки"},
        {"id": "cane", "label": "Трость"},
        {"id": "coffee", "label": "Чашка кофе"},
        {"id": "sunglasses", "label": "Солнечные очки"},
        {"id": "briefcase", "label": "Портфель"},
        {"id": "balloon", "label": "Воздушный шарик"},
        {"id": "umbrella", "label": "Зонт"},
    ],
}

DEFAULT_OUTFIT = {"hat": "none", "clothes": "none", "accessory": "none"}

GRUMPY_REPLIES = [
    "эй, ты что, затыкаешь меня?",
    "я вообще-то важные вещи говорю!",
    "ну и ладно, буду молчать. Обидно.",
    "могла бы и повежливее быть, между прочим.",
    "так и знала, что меня никто не слушает.",
]

def draw_coin_on_canvas(canvas, cx, cy, r, mood="normal", outfit=None, tag="coin"):
    outfit = outfit or DEFAULT_OUTFIT
    mc = MASCOT_COLORS

    fill = {
        "normal": mc["coin_fill"],
        "warning": mc["coin_fill_warning"],
        "over": mc["coin_fill_over"],
    }.get(mood, mc["coin_fill"])

    if outfit.get("clothes") == "cape":
        canvas.create_polygon(
            cx - r * 0.9, cy - r * 0.2, cx - r * 1.3, cy + r * 1.5, cx + r * 1.3, cy + r * 1.5,
            cx + r * 0.9, cy - r * 0.2,
            fill="#8B1E1E", outline="#5E1212", width=2, tags=(tag,)
        )

    canvas.create_oval(
        cx - r, cy - r, cx + r, cy + r,
        fill=fill, outline=mc["coin_edge"], width=4, tags=(tag,)
    )
    canvas.create_oval(
        cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78,
        outline=mc["coin_edge"], width=2, dash=(3, 4), tags=(tag,)
    )
    canvas.create_text(
        cx, cy - r * 0.24, text="₽", font=("Segoe UI", int(r * 0.5), "bold"),
        fill=mc["coin_edge"], tags=(tag,)
    )

    if outfit.get("clothes") == "fur_coat":
        canvas.create_arc(
            cx - r * 1.05, cy + r * 0.1, cx + r * 1.05, cy + r * 1.5,
            start=180, extent=180, fill="#F2EDE4", outline="#C9C0AE", width=2, tags=(tag,)
        )
        canvas.create_oval(
            cx - r * 1.05 - 4, cy + r * 0.05, cx - r * 0.75, cy + r * 0.4,
            fill="#F2EDE4", outline="#C9C0AE", tags=(tag,)
        )
        canvas.create_oval(
            cx + r * 0.75, cy + r * 0.05, cx + r * 1.05 + 4, cy + r * 0.4,
            fill="#F2EDE4", outline="#C9C0AE", tags=(tag,)
        )

    if outfit.get("clothes") == "bowtie":
        canvas.create_polygon(
            cx - r * 0.22, cy + r * 0.62, cx - r * 0.04, cy + r * 0.72, cx - r * 0.22, cy + r * 0.82,
            fill="#993C1D", outline="#5E2210", tags=(tag,)
        )
        canvas.create_polygon(
            cx + r * 0.22, cy + r * 0.62, cx + r * 0.04, cy + r * 0.72, cx + r * 0.22, cy + r * 0.82,
            fill="#993C1D", outline="#5E2210", tags=(tag,)
        )
        canvas.create_oval(
            cx - r * 0.06, cy + r * 0.66, cx + r * 0.06, cy + r * 0.78,
            fill="#7A2E15", outline="", tags=(tag,)
        )

    if outfit.get("clothes") == "scarf":
        canvas.create_rectangle(
            cx - r * 0.7, cy + r * 0.5, cx + r * 0.7, cy + r * 0.72,
            fill="#993556", outline="#5E1F35", width=2, tags=(tag,)
        )
        canvas.create_rectangle(
            cx + r * 0.1, cy + r * 0.68, cx + r * 0.32, cy + r * 1.35,
            fill="#993556", outline="#5E1F35", width=2, tags=(tag,)
        )

    if outfit.get("clothes") == "tie":
        canvas.create_polygon(
            cx - r * 0.08, cy + r * 0.6, cx + r * 0.08, cy + r * 0.6,
            cx + r * 0.14, cy + r * 1.05, cx, cy + r * 1.2, cx - r * 0.14, cy + r * 1.05,
            fill="#993C1D", outline="#5E2210", tags=(tag,)
        )
        canvas.create_oval(
            cx - r * 0.1, cy + r * 0.52, cx + r * 0.1, cy + r * 0.66,
            fill="#7A2E15", outline="", tags=(tag,)
        )

    if outfit.get("clothes") == "necklace":
        canvas.create_arc(
            cx - r * 0.55, cy + r * 0.25, cx + r * 0.55, cy + r * 0.85,
            start=200, extent=140, style="arc", outline="#E5C158", width=3, tags=(tag,)
        )
        for angle_deg in (200, 235, 270, 305, 340):
            rad = math.radians(angle_deg)
            bx = cx + r * 0.55 * math.cos(rad)
            by = cy + r * 0.55 * math.sin(rad) + r * 0.55
            canvas.create_oval(bx - 3, by - 3, bx + 3, by + 3, fill="#E5C158", outline="", tags=(tag,))

    eye_y = cy + r * 0.1
    face = mc["face"]
    if mood == "normal":
        canvas.create_oval(cx - r * 0.36, eye_y - r * 0.08, cx - r * 0.2, eye_y + r * 0.08, fill=face, outline="", tags=(tag,))
        canvas.create_oval(cx + r * 0.2, eye_y - r * 0.08, cx + r * 0.36, eye_y + r * 0.08, fill=face, outline="", tags=(tag,))
        canvas.create_line(
            cx - r * 0.32, cy + r * 0.42, cx, cy + r * 0.56, cx + r * 0.32, cy + r * 0.42,
            fill=face, width=3, smooth=True, tags=(tag,)
        )
    elif mood == "warning":
        canvas.create_oval(cx - r * 0.37, eye_y - r * 0.1, cx - r * 0.17, eye_y + r * 0.1, outline=face, width=3, tags=(tag,))
        canvas.create_oval(cx + r * 0.17, eye_y - r * 0.1, cx + r * 0.37, eye_y + r * 0.1, outline=face, width=3, tags=(tag,))
        canvas.create_line(
            cx - r * 0.32, cy + r * 0.48, cx, cy + r * 0.4, cx + r * 0.32, cy + r * 0.48,
            fill=face, width=3, smooth=True, tags=(tag,)
        )
    else:
        canvas.create_oval(cx - r * 0.38, eye_y - r * 0.12, cx - r * 0.16, eye_y + r * 0.12, fill=face, outline="", tags=(tag,))
        canvas.create_oval(cx + r * 0.16, eye_y - r * 0.12, cx + r * 0.38, eye_y + r * 0.12, fill=face, outline="", tags=(tag,))
        canvas.create_oval(
            cx - r * 0.16, cy + r * 0.34, cx + r * 0.16, cy + r * 0.58,
            outline=face, width=3, tags=(tag,)
        )

    hat = outfit.get("hat", "none")
    top_y = cy - r
    if hat == "top_hat":
        canvas.create_rectangle(cx - r * 0.5, top_y - r * 0.5, cx + r * 0.5, top_y + r * 0.06,
                                 fill="#2B2A27", outline="#111", tags=(tag,))
        canvas.create_rectangle(cx - r * 0.66, top_y, cx + r * 0.66, top_y + r * 0.12,
                                 fill="#2B2A27", outline="#111", tags=(tag,))
        canvas.create_rectangle(cx - r * 0.5, top_y - r * 0.08, cx + r * 0.5, top_y,
                                 fill="#993C1D", outline="", tags=(tag,))
    elif hat == "crown":
        canvas.create_polygon(
            cx - r * 0.5, top_y + r * 0.1,
            cx - r * 0.32, top_y - r * 0.32,
            cx - r * 0.1, top_y + r * 0.02,
            cx, top_y - r * 0.42,
            cx + r * 0.1, top_y + r * 0.02,
            cx + r * 0.32, top_y - r * 0.32,
            cx + r * 0.5, top_y + r * 0.1,
            fill="#FAC775", outline="#BA7517", width=2, tags=(tag,)
        )
        for dx in (-0.32, 0, 0.32):
            canvas.create_oval(
                cx + r * dx - 3, top_y - r * 0.34, cx + r * dx + 3, top_y - r * 0.28,
                fill="#D4537E", outline="", tags=(tag,)
            )
    elif hat == "cap":
        canvas.create_arc(
            cx - r * 0.55, top_y - r * 0.15, cx + r * 0.55, top_y + r * 0.45,
            start=0, extent=180, fill="#993556", outline="#5E1F35", tags=(tag,)
        )
        canvas.create_line(cx - r * 0.5, top_y + r * 0.16, cx + r * 0.5, top_y + r * 0.16,
                            fill="#5E1F35", width=2, tags=(tag,))
    elif hat == "party":
        canvas.create_polygon(
            cx - r * 0.4, top_y + r * 0.2, cx + r * 0.4, top_y + r * 0.2, cx, top_y - r * 0.65,
            fill="#7F77DD", outline="#4A428F", width=2, tags=(tag,)
        )
        canvas.create_oval(cx - 5, top_y - r * 0.65 - 5, cx + 5, top_y - r * 0.65 + 5,
                            fill="#FAC775", outline="", tags=(tag,))
    elif hat == "beanie":
        canvas.create_arc(
            cx - r * 0.5, top_y - r * 0.15, cx + r * 0.5, top_y + r * 0.5,
            start=0, extent=180, fill="#378ADD", outline="#1F5A9E", tags=(tag,)
        )
        canvas.create_rectangle(cx - r * 0.5, top_y + r * 0.14, cx + r * 0.5, top_y + r * 0.26,
                                 fill="#1F5A9E", outline="", tags=(tag,))
        canvas.create_oval(cx - 5, top_y - r * 0.2, cx + 5, top_y - r * 0.1,
                            fill="#FAFAFA", outline="", tags=(tag,))
    elif hat == "graduate":
        canvas.create_rectangle(cx - r * 0.05, top_y - r * 0.1, cx + r * 0.05, top_y + r * 0.18,
                                 fill="#2B2A27", outline="", tags=(tag,))
        canvas.create_polygon(
            cx - r * 0.6, top_y + r * 0.14, cx + r * 0.6, top_y + r * 0.14,
            cx, top_y - r * 0.22,
            fill="#2B2A27", outline="#111", tags=(tag,)
        )
        canvas.create_oval(cx - r * 0.06, top_y - r * 0.32, cx + r * 0.06, top_y - r * 0.2,
                            fill="#FAC775", outline="", tags=(tag,))
    elif hat == "santa":
        canvas.create_polygon(
            cx - r * 0.5, top_y + r * 0.2, cx + r * 0.15, top_y + r * 0.2,
            cx + r * 0.55, top_y - r * 0.55,
            fill="#C93C3C", outline="#8E1E1E", width=2, tags=(tag,)
        )
        canvas.create_rectangle(cx - r * 0.52, top_y + r * 0.1, cx + r * 0.2, top_y + r * 0.24,
                                 fill="#FFFFFF", outline="", tags=(tag,))
        canvas.create_oval(cx + r * 0.48, top_y - r * 0.62, cx + r * 0.64, top_y - r * 0.46,
                            fill="#FFFFFF", outline="", tags=(tag,))
    elif hat == "beret":
        canvas.create_oval(cx - r * 0.55, top_y - r * 0.1, cx + r * 0.45, top_y + r * 0.32,
                            fill="#993556", outline="#5E1F35", width=2, tags=(tag,))
        canvas.create_oval(cx - r * 0.06, top_y - r * 0.22, cx + r * 0.06, top_y - r * 0.12,
                            fill="#5E1F35", outline="", tags=(tag,))

    acc = outfit.get("accessory", "none")
    if acc == "glasses":
        canvas.create_oval(cx - r * 0.4, eye_y - r * 0.14, cx - r * 0.14, eye_y + r * 0.14,
                            outline="#2B2A27", width=2, tags=(tag,))
        canvas.create_oval(cx + r * 0.14, eye_y - r * 0.14, cx + r * 0.4, eye_y + r * 0.14,
                            outline="#2B2A27", width=2, tags=(tag,))
        canvas.create_line(cx - r * 0.14, eye_y, cx + r * 0.14, eye_y, fill="#2B2A27", width=2, tags=(tag,))
    elif acc == "cane":
        canvas.create_line(cx + r * 0.9, cy + r * 0.3, cx + r * 0.9, cy + r * 1.3,
                            fill="#5B3A0A", width=3, tags=(tag,))
        canvas.create_arc(cx + r * 0.78, cy + r * 0.14, cx + r * 1.02, cy + r * 0.4,
                           start=0, extent=180, style="arc", outline="#5B3A0A", width=3, tags=(tag,))
    elif acc == "coffee":
        canvas.create_rectangle(cx - r * 1.15, cy + r * 0.5, cx - r * 0.85, cy + r * 0.78,
                                 fill="#FFFFFF", outline="#BA7517", tags=(tag,))
        canvas.create_arc(cx - r * 0.9, cy + r * 0.55, cx - r * 0.78, cy + r * 0.72,
                           start=270, extent=180, style="arc", outline="#BA7517", width=2, tags=(tag,))
    elif acc == "sunglasses":
        canvas.create_rectangle(cx - r * 0.4, eye_y - r * 0.12, cx - r * 0.12, eye_y + r * 0.12,
                                 fill="#2B2A27", outline="#111", tags=(tag,))
        canvas.create_rectangle(cx + r * 0.12, eye_y - r * 0.12, cx + r * 0.4, eye_y + r * 0.12,
                                 fill="#2B2A27", outline="#111", tags=(tag,))
        canvas.create_line(cx - r * 0.12, eye_y, cx + r * 0.12, eye_y, fill="#2B2A27", width=2, tags=(tag,))
    elif acc == "briefcase":
        canvas.create_rectangle(cx + r * 0.7, cy + r * 0.55, cx + r * 1.25, cy + r * 0.95,
                                 fill="#5B3A0A", outline="#3A2506", width=2, tags=(tag,))
        canvas.create_rectangle(cx + r * 0.9, cy + r * 0.45, cx + r * 1.05, cy + r * 0.55,
                                 outline="#3A2506", width=2, tags=(tag,))
        canvas.create_line(cx + r * 0.7, cy + r * 0.75, cx + r * 1.25, cy + r * 0.75,
                            fill="#3A2506", width=1, tags=(tag,))
    elif acc == "balloon":
        canvas.create_oval(cx + r * 0.75, cy - r * 0.9, cx + r * 1.2, cy - r * 0.4,
                            fill="#D4537E", outline="#993556", width=2, tags=(tag,))
        canvas.create_line(cx + r * 0.97, cy - r * 0.4, cx + r * 0.85, cy + r * 0.55,
                            fill="#5B3A0A", width=1, tags=(tag,))
    elif acc == "umbrella":
        canvas.create_arc(cx - r * 1.1, cy - r * 1.1, cx - r * 0.5, cy - r * 0.5,
                           start=0, extent=180, fill="#378ADD", outline="#1F5A9E", width=2, tags=(tag,))
        canvas.create_line(cx - r * 0.8, cy - r * 0.5, cx - r * 0.8, cy + r * 0.6,
                            fill="#5B3A0A", width=2, tags=(tag,))

def mood_for_summary_row(row):
    limit = row["monthly_limit"] or 0
    spent = row["total_spent"] or 0
    if limit <= 0:
        return "normal"
    if spent > limit:
        return "over"
    if spent >= 0.8 * limit:
        return "warning"
    return "normal"

def _draw_message_box(canvas, x, y, width, text, font):
    """Size the speech bubble to the actual wrapped text, including DPI scaling."""
    colors = MASCOT_COLORS
    padding = 14
    text_id = canvas.create_text(
        x + padding, y + padding, text=text, font=font, anchor="nw",
        fill=colors["bubble_text"], width=max(24, width - 2 * padding),
        justify="left", tags=("bubble", "bubble_text"),
    )
    text_bounds = canvas.bbox(text_id)
    bottom = text_bounds[3] if text_bounds else y + padding
    height = max(62, bottom - y + padding)
    frame_id = canvas.create_rectangle(
        x, y, x + width, y + height,
        fill=colors["bubble_bg"], outline=colors["bubble_border"], width=2,
        tags=("bubble", "bubble_frame"),
    )
    canvas.tag_lower(frame_id, text_id)
    return height


def _bind_canvas_scrolling(canvas, scrollbar):
    def scroll(event):
        if getattr(event, "num", None) == 4:
            units = -1
        elif getattr(event, "num", None) == 5:
            units = 1
        else:
            delta = getattr(event, "delta", 0)
            if not delta:
                return "break"
            units = -max(1, abs(int(delta / 120))) if delta > 0 else max(1, abs(int(delta / 120)))
        if canvas.yview() != (0.0, 1.0):
            canvas.yview_scroll(units, "units")
        return "break"

    for widget in (canvas, scrollbar):
        widget.bind("<MouseWheel>", scroll)
        widget.bind("<Button-4>", scroll)
        widget.bind("<Button-5>", scroll)
    canvas.bind("<Prior>", lambda event: canvas.yview_scroll(-1, "pages"))
    canvas.bind("<Next>", lambda event: canvas.yview_scroll(1, "pages"))
    canvas.bind("<Home>", lambda event: canvas.yview_moveto(0))
    canvas.bind("<End>", lambda event: canvas.yview_moveto(1))


class CoinMascot(tk.Toplevel):

    SIZE = 150

    def __init__(self, parent, outfit=None, mood="normal", message=None):
        super().__init__(parent)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        try:
            self.attributes("-alpha", 0.0)
        except tk.TclError:
            pass

        self.outfit = outfit or DEFAULT_OUTFIT
        self.mood = mood
        self.message = message
        self._closing = False
        self._grumpy_index = 0
        self._parent = parent
        self._animation_after = None
        self._fade_after = None
        self._motion_token = 0

        bg = "#FFFFFF"
        self.configure(bg=bg)

        # Closing stays available even when the notification is scrolled down.
        self._header = tk.Frame(self, bg=bg)
        self._header.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.close_button = tk.Button(
            self._header, text="×", command=self._on_close_click,
            font=("Segoe UI", 12, "bold"), bg=bg,
            fg=MASCOT_COLORS["bubble_border"], activebackground=bg,
            activeforeground="#993C1D", relief="flat", borderwidth=0,
            padx=8, pady=0, cursor="hand2",
        )
        self.close_button.pack(side="right", padx=4, pady=2)
        self.bind("<Escape>", lambda event: self._on_close_click())

        available_width = max(180, self.winfo_vrootwidth() - 64)
        self._content_width = min(500, available_width)
        self._horizontal = self._content_width >= 420
        self._coin_cx = self.SIZE // 2 if self._horizontal else self._content_width / 2
        self._coin_r = self.SIZE // 2 - 26
        self._coin_cy = 120
        self.canvas = tk.Canvas(
            self, width=self._content_width, height=220, bg=bg,
            highlightthickness=0, yscrollincrement=20, takefocus=True,
        )
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        _bind_canvas_scrolling(self.canvas, self.scrollbar)

        self._bubble_x = self.SIZE + 20 if self._horizontal else 14
        self._bubble_w = self._content_width - self._bubble_x - 14
        self._bubble_y = 14
        self._redraw_coin()
        self._draw_bubble(message or "")

        self.canvas.tag_bind("coin", "<Button-1>", self._on_coin_click)
        self.canvas.tag_bind("coin", "<Enter>", lambda e: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind("coin", "<Leave>", lambda e: self.canvas.configure(cursor=""))

        self.update_idletasks()
        self._position(parent)
        self._fade_in()

        animation = self._shake if mood == "over" else self._bounce
        self._animation_after = self.after(150, animation)

    def _position(self, parent):
        parent.update_idletasks()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        w, h = self.winfo_width(), self.winfo_height()
        x = px + (pw - w) // 2
        y = py + (ph - h) // 3
        vx, vy = self.winfo_vrootx(), self.winfo_vrooty()
        right = vx + self.winfo_vrootwidth()
        bottom = vy + self.winfo_vrootheight()
        x = max(vx, min(x, right - w))
        y = max(vy, min(y, bottom - h))
        self.geometry(f"{x:+d}{y:+d}")

    def _redraw_coin(self):
        self.canvas.delete("coin")
        draw_coin_on_canvas(
            self.canvas, self._coin_cx, self._coin_cy, self._coin_r,
            mood=self.mood, outfit=self.outfit, tag="coin"
        )

    def _draw_bubble(self, text):
        c = self.canvas
        c.delete("bubble")
        mc = MASCOT_COLORS
        self.message = text
        coin_bounds = c.bbox("coin")
        coin_bottom = coin_bounds[3] if coin_bounds else self.SIZE + 40
        x, w = self._bubble_x, self._bubble_w
        y = 14 if self._horizontal else coin_bottom + 24
        self._bubble_y = y
        content_bottom = coin_bottom + 22
        if text:
            h = _draw_message_box(c, x, y, w, text, ("Segoe UI", 10))
            if self._horizontal:
                tail_y = min(max(y + 20, self._coin_cy), y + h - 16)
                points = (x - 10, tail_y, x + 2, tail_y - 6, x + 2, tail_y + 6)
            else:
                points = (self._coin_cx - 8, y + 2, self._coin_cx + 8, y + 2,
                          self._coin_cx, y - 12)
            tail = c.create_polygon(
                *points, fill=mc["bubble_bg"], outline=mc["bubble_border"], tags=("bubble",),
            )
            c.tag_lower(tail, "bubble_frame")
            content_bottom = max(content_bottom, y + h + 14)

        max_height = max(80, min(560, self.winfo_vrootheight() - self._header.winfo_reqheight() - 64))
        viewport_height = min(content_bottom, max_height)
        c.configure(height=viewport_height, scrollregion=(0, 0, self._content_width, content_bottom))
        if content_bottom > viewport_height:
            self.scrollbar.grid(row=1, column=1, sticky="ns")
        else:
            self.scrollbar.grid_remove()
        c.yview_moveto(0)
        self.update_idletasks()
        self._position(self._parent)

    def _on_close_click(self):
        if self._closing:
            return
        self._fade_out()

    def _on_coin_click(self, event):
        reply = GRUMPY_REPLIES[self._grumpy_index % len(GRUMPY_REPLIES)]
        self._grumpy_index += 1
        self._cancel_motion()
        self.mood = "over"
        self._redraw_coin()
        self._draw_bubble(reply)
        self._nudge()

    def _fade_in(self, alpha=0.0):
        if self._closing:
            return
        alpha = min(alpha + 0.18, 1.0)
        try:
            self.attributes("-alpha", alpha)
        except tk.TclError:
            return
        if alpha < 1.0:
            self._fade_after = self.after(15, lambda: self._fade_in(alpha))

    def _fade_out(self, alpha=1.0):
        if not self._closing:
            self._cancel_motion()
            if self._fade_after is not None:
                self.after_cancel(self._fade_after)
        self._closing = True
        alpha = max(alpha - 0.14, 0.0)
        try:
            self.attributes("-alpha", alpha)
        except tk.TclError:
            self.destroy()
            return
        if alpha > 0.0:
            self._fade_after = self.after(15, lambda: self._fade_out(alpha))
        else:
            self.destroy()

    def _cancel_motion(self):
        self._motion_token += 1
        if self._animation_after is not None:
            self.after_cancel(self._animation_after)
            self._animation_after = None

    def _animate(self, offsets, axis, interval):
        self._cancel_motion()
        self._redraw_coin()
        token = self._motion_token

        def step(index=0):
            if self._closing or token != self._motion_token:
                return
            if index >= len(offsets):
                self._animation_after = None
                return
            delta = offsets[index] - (offsets[index - 1] if index else 0)
            self.canvas.move("coin", delta if axis == "x" else 0, delta if axis == "y" else 0)
            self._animation_after = self.after(interval, lambda: step(index + 1))

        step()

    def _bounce(self):
        self._animate([0, -6, -12, -16, -12, -6, 0], "y", 45)

    def _shake(self):
        self._animate([-8, 8, -8, 8, -6, 6, -4, 4, 0], "x", 55)

    def _nudge(self):
        self._animate([-5, 5, -3, 0], "x", 50)

    def destroy(self):
        self._closing = True
        self._cancel_motion()
        if self._fade_after is not None:
            self.after_cancel(self._fade_after)
            self._fade_after = None
        super().destroy()

class MascotPanel(tk.Frame):

    def __init__(self, parent, colors, outfit=None, get_outfit=None):
        super().__init__(parent, bg=colors["surface"])
        self.colors = colors
        self.outfit = outfit or DEFAULT_OUTFIT
        self._get_outfit = get_outfit
        self._grumpy_index = 0
        self._redraw_after = None
        self._animation_after = None
        self._motion_token = 0
        self.mood = "normal"
        self.message = "Сформируй отчёт — расскажу, как дела с бюджетом."

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(
            self, width=240, height=280, bg=colors["surface"],
            highlightthickness=0, yscrollincrement=20, takefocus=True,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew", pady=(4, 0))
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        _bind_canvas_scrolling(self.canvas, self.scrollbar)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self._coin_cx, self._coin_cy, self._coin_r = 120, 100, 48
        self._bubble_x, self._bubble_y, self._bubble_w = 14, 176, 212

        self._redraw()
        self.canvas.tag_bind("coin", "<Button-1>", self._on_coin_click)
        self.canvas.tag_bind("coin", "<Enter>", lambda e: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind("coin", "<Leave>", lambda e: self.canvas.configure(cursor=""))

    def set_theme_colors(self, colors):
        self.colors = colors
        self.configure(bg=colors["surface"])
        self.canvas.configure(bg=colors["surface"])
        self._redraw()

    def update_state(self, mood, message):
        self.mood = mood
        self.message = message or ""
        self._grumpy_index = 0
        self._redraw()
        self.canvas.yview_moveto(0)

    def refresh_outfit(self):
        self._redraw()

    def _current_outfit(self):
        if self._get_outfit:
            return self._get_outfit()
        return self.outfit

    def _on_canvas_configure(self, event):
        if self._redraw_after is None:
            self._redraw_after = self.after_idle(self._resize_content)

    def _resize_content(self):
        self._redraw_after = None
        self._redraw()

    def _redraw(self):
        self._cancel_motion()
        self.canvas.delete("coin", "bubble")
        width = self.canvas.winfo_width()
        if width <= 1:
            width = int(self.canvas.cget("width"))
        self._coin_cx = width / 2
        self._bubble_w = max(52, width - 28)
        draw_coin_on_canvas(
            self.canvas, self._coin_cx, self._coin_cy, self._coin_r,
            mood=self.mood, outfit=self._current_outfit(), tag="coin"
        )
        coin_bounds = self.canvas.bbox("coin")
        self._bubble_y = max(176, coin_bounds[3] + 24)
        self._draw_bubble(self.message)

    def _draw_bubble(self, text):
        c = self.canvas
        c.delete("bubble")
        mc = MASCOT_COLORS
        x, y, w = self._bubble_x, self._bubble_y, self._bubble_w
        h = _draw_message_box(c, x, y, w, text, ("Segoe UI", 9))

        tail = c.create_polygon(
            self._coin_cx - 8, y + 2, self._coin_cx + 6, y + 2, self._coin_cx - 2, y - 12,
            fill=mc["bubble_bg"], outline=mc["bubble_border"], tags=("bubble",)
        )
        c.tag_lower(tail, "bubble_frame")
        content_height = y + h + 14
        width = max(c.winfo_width(), int(c.cget("width"))) if c.winfo_width() <= 1 else c.winfo_width()
        c.configure(scrollregion=(0, 0, width, content_height))
        viewport_height = c.winfo_height()
        if viewport_height <= 1:
            viewport_height = int(c.cget("height"))
        if content_height > viewport_height:
            self.scrollbar.grid(row=0, column=1, sticky="ns", pady=(4, 0))
        else:
            self.scrollbar.grid_remove()
            c.yview_moveto(0)

    def _on_coin_click(self, event):
        reply = GRUMPY_REPLIES[self._grumpy_index % len(GRUMPY_REPLIES)]
        self._grumpy_index += 1
        self.message = reply
        self._redraw()
        # A click changes only the drawn expression, never the report's status.
        self.canvas.delete("coin")
        draw_coin_on_canvas(
            self.canvas, self._coin_cx, self._coin_cy, self._coin_r,
            mood="over", outfit=self._current_outfit(), tag="coin",
        )
        self.canvas.yview_moveto(0)
        self._nudge()

    def _cancel_motion(self):
        self._motion_token += 1
        if self._animation_after is not None:
            self.after_cancel(self._animation_after)
            self._animation_after = None

    def _nudge(self):
        self._cancel_motion()
        token = self._motion_token
        offsets = [-5, 5, -3, 0]

        def move(step=0):
            if token != self._motion_token:
                return
            if step >= len(offsets):
                self._animation_after = None
                self._redraw()
                return
            dx = offsets[step] - (offsets[step - 1] if step else 0)
            self.canvas.move("coin", dx, 0)
            self._animation_after = self.after(50, lambda: move(step + 1))

        move()

    def destroy(self):
        self._cancel_motion()
        if self._redraw_after is not None:
            self.after_cancel(self._redraw_after)
            self._redraw_after = None
        super().destroy()

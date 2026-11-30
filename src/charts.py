CHART_SEGMENT_COLORS = [
    "#7F77DD", "#5DCAA5", "#F0997B", "#ED93B1", "#85B7EB",
    "#97C459", "#FAC775", "#D4537E", "#B4B2A9", "#378ADD",
]

def draw_pie_chart(canvas, data, width, height, colors):
    canvas.delete("all")
    canvas.configure(width=width, height=height, bg=colors["surface"])

    total = sum(d["value"] for d in data if d["value"] > 0)
    filtered = [d for d in data if d["value"] > 0]

    if total <= 0 or not filtered:
        canvas.create_text(
            width // 2, height // 2, text="Нет данных за выбранный месяц",
            fill=colors["text_muted"], font=("Segoe UI", 10)
        )
        return

    cx, cy = width * 0.34, height / 2
    radius = min(cx, cy) - 14

    if len(filtered) == 1:

        canvas.create_oval(
            cx - radius, cy - radius, cx + radius, cy + radius,
            fill=CHART_SEGMENT_COLORS[0], outline=colors["surface"], width=2
        )
        legend_x = width * 0.60
        canvas.create_rectangle(legend_x, 14, legend_x + 12, 26, fill=CHART_SEGMENT_COLORS[0], outline="")
        canvas.create_text(
            legend_x + 18, 20, text=f"{filtered[0]['label']}  100%", anchor="w",
            fill=colors["text"], font=("Segoe UI", 9)
        )
        return

    start_angle = 90.0
    legend_x = width * 0.60
    legend_y = 14
    legend_row_h = 20

    for i, item in enumerate(filtered):
        fraction = item["value"] / total
        extent = -fraction * 360.0
        color = CHART_SEGMENT_COLORS[i % len(CHART_SEGMENT_COLORS)]

        canvas.create_arc(
            cx - radius, cy - radius, cx + radius, cy + radius,
            start=start_angle, extent=extent, fill=color, outline=colors["surface"], width=2
        )
        start_angle += extent

        pct = fraction * 100
        canvas.create_rectangle(
            legend_x, legend_y + i * legend_row_h, legend_x + 12, legend_y + 12 + i * legend_row_h,
            fill=color, outline=""
        )
        label = f"{item['label']}  {pct:.0f}%"
        canvas.create_text(
            legend_x + 18, legend_y + 6 + i * legend_row_h, text=label, anchor="w",
            fill=colors["text"], font=("Segoe UI", 9)
        )

def draw_bar_chart(canvas, data, width, height, colors):
    canvas.delete("all")
    canvas.configure(width=width, height=height, bg=colors["surface"])

    if not data:
        canvas.create_text(
            width // 2, height // 2, text="Нет категорий",
            fill=colors["text_muted"], font=("Segoe UI", 10)
        )
        return

    margin_left = 50
    margin_top = 16
    margin_right = 16
    chart_w = width - margin_left - margin_right

    n = len(data)
    group_w = chart_w / n
    approx_char_w = 6.5
    max_chars = max(1, int(group_w / approx_char_w))
    use_numeric_labels = max_chars < 6

    legend_rows = 0
    if use_numeric_labels:
        col_w = 105
        cols = max(1, int(width / col_w))
        legend_rows = -(-n // cols)

    margin_bottom = 46 + (legend_rows * 14 if use_numeric_labels else 0)
    chart_h = height - margin_top - margin_bottom

    max_value = max((max(d["spent"], d["limit"]) for d in data), default=0)
    if max_value <= 0:
        max_value = 1

    steps = 4
    for s in range(steps + 1):
        y = margin_top + chart_h - (chart_h * s / steps)
        value = max_value * s / steps
        canvas.create_line(margin_left, y, width - margin_right, y, fill=colors["border"])
        canvas.create_text(
            margin_left - 8, y, text=f"{value:,.0f}".replace(",", " "), anchor="e",
            fill=colors["text_muted"], font=("Segoe UI", 8)
        )

    n = len(data)
    group_w = chart_w / n
    bar_w = min(group_w * 0.32, 26)

    for i, item in enumerate(data):
        group_center = margin_left + group_w * i + group_w / 2

        spent_h = (item["spent"] / max_value) * chart_h
        limit_h = (item["limit"] / max_value) * chart_h

        spent_color = colors["danger"] if item["spent"] > item["limit"] > 0 else colors["accent"]

        x_spent = group_center - bar_w - 2
        canvas.create_rectangle(
            x_spent, margin_top + chart_h - spent_h, x_spent + bar_w, margin_top + chart_h,
            fill=spent_color, outline=""
        )

        x_limit = group_center + 2
        canvas.create_rectangle(
            x_limit, margin_top + chart_h - limit_h, x_limit + bar_w, margin_top + chart_h,
            fill=colors["border"], outline=""
        )

        if use_numeric_labels:
            label = str(i + 1)
        else:
            label = item["label"]
            if len(label) > max_chars:
                label = label[:max(1, max_chars - 1)] + "…"
        canvas.create_text(
            group_center, margin_top + chart_h + 10, text=label, anchor="n",
            fill=colors["text"], font=("Segoe UI", 8)
        )

    if use_numeric_labels:

        legend_top = margin_top + chart_h + 24
        col_w = 105
        cols = max(1, int(width / col_w))
        for i, item in enumerate(data):
            col = i % cols
            row = i // cols
            lx = margin_left + col * col_w
            ly = legend_top + row * 14
            canvas.create_text(
                lx, ly, text=f"{i + 1}. {item['label']}", anchor="w",
                fill=colors["text_muted"], font=("Segoe UI", 7)
            )

    legend_y = 8
    canvas.create_rectangle(width - 150, legend_y, width - 138, legend_y + 10, fill=colors["accent"], outline="")
    canvas.create_text(width - 132, legend_y + 5, text="потрачено", anchor="w", fill=colors["text"], font=("Segoe UI", 8))
    canvas.create_rectangle(width - 150, legend_y + 14, width - 138, legend_y + 24, fill=colors["border"], outline="")
    canvas.create_text(width - 132, legend_y + 19, text="лимит", anchor="w", fill=colors["text"], font=("Segoe UI", 8))

def draw_line_chart(canvas, data, width, height, colors):
    canvas.delete("all")
    canvas.configure(width=width, height=height, bg=colors["surface"])

    if not data:
        canvas.create_text(
            width // 2, height // 2, text="Нет данных за выбранный месяц",
            fill=colors["text_muted"], font=("Segoe UI", 10)
        )
        return

    margin_left = 50
    margin_bottom = 28
    margin_top = 16
    margin_right = 16
    chart_w = width - margin_left - margin_right
    chart_h = height - margin_top - margin_bottom

    max_value = max((d["total"] for d in data), default=0)
    if max_value <= 0:
        max_value = 1

    steps = 4
    for s in range(steps + 1):
        y = margin_top + chart_h - (chart_h * s / steps)
        value = max_value * s / steps
        canvas.create_line(margin_left, y, width - margin_right, y, fill=colors["border"])
        canvas.create_text(
            margin_left - 8, y, text=f"{value:,.0f}".replace(",", " "), anchor="e",
            fill=colors["text_muted"], font=("Segoe UI", 8)
        )

    n = len(data)
    step_x = chart_w / max(n - 1, 1)

    points = []
    for i, item in enumerate(data):
        x = margin_left + step_x * i
        y = margin_top + chart_h - (item["total"] / max_value) * chart_h
        points.append((x, y))

    if len(points) > 1:
        poly = [margin_left, margin_top + chart_h]
        for x, y in points:
            poly.extend([x, y])
        poly.extend([margin_left + step_x * (n - 1), margin_top + chart_h])
        canvas.create_polygon(poly, fill=colors["accent_light"], outline="")

    for i in range(len(points) - 1):
        canvas.create_line(*points[i], *points[i + 1], fill=colors["accent"], width=2, smooth=True)

    for i, item in enumerate(data):
        if item["total"] > 0:
            x, y = points[i]
            canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=colors["accent"], outline="")

    label_every = max(1, n // 8)
    for i, item in enumerate(data):
        if i % label_every == 0 or i == n - 1:
            x, _ = points[i]
            canvas.create_text(
                x, margin_top + chart_h + 8, text=str(item["day"]), anchor="n",
                fill=colors["text_muted"], font=("Segoe UI", 8)
            )

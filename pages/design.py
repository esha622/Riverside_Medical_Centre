import tkinter as tk
from tkinter import ttk
from datetime import date
from collections import Counter
import calendar

PRIMARY = "#3838EC"
PRIMARY_DARK = "#2929C7"
PRIMARY_LIGHT = "#EEEEFF"

BG = "#F5F6FA"
WHITE = "#FFFFFF"
TEXT = "#181B29"
MUTED = "#74798C"
BORDER = "#E5E7EF"

GREEN = "#16A36D"
GREEN_LIGHT = "#E8F7EF"

RED = "#DC5262"
RED_LIGHT = "#FDECEF"

ORANGE = "#D99028"
ORANGE_LIGHT = "#FFF4DF"

FONT = "Helvetica"

def configure_styles(root):

    root.configure(bg=BG)

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background=WHITE,
        foreground=TEXT,
        fieldbackground=WHITE,
        borderwidth=0,
        rowheight=42,
        font=(FONT, 11)
    )

    style.configure(
        "Treeview.Heading",
        background="#F0F1F7",
        foreground=MUTED,
        relief="flat",
        padding=10,
        font=(FONT, 10, "bold")
    )

    style.map(
        "Treeview",
        background=[("selected", PRIMARY_LIGHT)],
        foreground=[("selected", PRIMARY)]
    )

    style.map(
        "Treeview.Heading",
        background=[("active", "#E7E8F2")]
    )

    style.configure(
        "TCombobox",
        padding=9,
        fieldbackground=WHITE,
        background=WHITE,
        foreground=TEXT,
        arrowcolor=PRIMARY,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER
    )

    style.map(
        "TCombobox",
        fieldbackground=[("readonly", WHITE)],
        foreground=[("readonly", TEXT)],
        selectbackground=[("readonly", WHITE)],
        selectforeground=[("readonly", TEXT)]
    )

    style.configure(
        "TCheckbutton",
        background=WHITE,
        foreground=TEXT,
        font=(FONT, 11)
    )

    style.configure(
        "Vertical.TScrollbar",
        background="#D7D9E5",
        troughcolor=BG,
        bordercolor=BG,
        arrowcolor=MUTED
    )

    style.configure(
        "Horizontal.TScrollbar",
        background="#D7D9E5",
        troughcolor=BG,
        bordercolor=BG,
        arrowcolor=MUTED
    )

def icon(parent, name, color=PRIMARY,
         background=PRIMARY_LIGHT, size=38):

    canvas = tk.Canvas(
        parent,
        width=size,
        height=size,
        bg=background,
        highlightthickness=0
    )

    scale = size / 40

    def line(*points):
        canvas.create_line(
            *[p * scale for p in points],
            fill=color,
            width=2,
            capstyle="round",
            joinstyle="round"
        )

    def rectangle(x1, y1, x2, y2):
        canvas.create_rectangle(
            x1 * scale,
            y1 * scale,
            x2 * scale,
            y2 * scale,
            outline=color,
            width=2
        )

    def circle(x1, y1, x2, y2):
        canvas.create_oval(
            x1 * scale,
            y1 * scale,
            x2 * scale,
            y2 * scale,
            outline=color,
            width=2
        )

    if name == "calendar":

        rectangle(9, 12, 31, 31)
        line(9, 18, 31, 18)
        line(14, 8, 14, 15)
        line(26, 8, 26, 15)
        line(14, 23, 17, 23)
        line(22, 23, 25, 23)

    elif name in ("patients", "user"):

        circle(15, 7, 25, 17)
        line(9, 32, 9, 27, 14, 22,
             26, 22, 31, 27, 31, 32)

    elif name == "staff":

        circle(10, 8, 19, 17)
        circle(23, 10, 31, 18)
        line(6, 31, 6, 25, 12, 21,
             18, 21, 23, 25, 23, 31)
        line(26, 22, 32, 24, 34, 30)

    elif name == "medical":

        rectangle(8, 13, 32, 31)
        rectangle(15, 8, 25, 13)
        line(20, 17, 20, 27)
        line(15, 22, 25, 22)

    elif name == "check":

        circle(7, 7, 33, 33)
        line(13, 20, 18, 25, 28, 14)

    elif name == "clock":

        circle(7, 7, 33, 33)
        line(20, 12, 20, 20, 27, 24)

    elif name == "reports":

        line(8, 8, 8, 32, 33, 32)
        rectangle(13, 22, 17, 32)
        rectangle(20, 15, 24, 32)
        rectangle(27, 9, 31, 32)

    elif name == "cancel":

        circle(7, 7, 33, 33)
        line(14, 14, 26, 26)
        line(26, 14, 14, 26)

    elif name == "record":

        rectangle(11, 7, 29, 33)
        line(15, 15, 25, 15)
        line(15, 21, 25, 21)
        line(15, 27, 22, 27)

    else:

        rectangle(8, 8, 18, 18)
        rectangle(22, 8, 32, 18)
        rectangle(8, 22, 18, 32)
        rectangle(22, 22, 32, 32)

    return canvas

def metric_cards(parent, metrics):

    container = tk.Frame(parent, bg=BG)
    container.pack(fill="x", pady=(0, 18))

    for index, metric in enumerate(metrics):

        title, value, description, symbol = metric

        container.grid_columnconfigure(
            index,
            weight=1,
            uniform="metrics"
        )

        card = tk.Frame(
            container,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=16,
            pady=16
        )

        card.grid(
            row=0,
            column=index,
            sticky="nsew",
            padx=(0, 12 if index < len(metrics)-1 else 0)
        )

        top = tk.Frame(card, bg=WHITE)
        top.pack(fill="x")

        tk.Label(
            top,
            text=title,
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 11),
            wraplength=150,
            justify="left"
        ).pack(side="left", anchor="w")

        icon(top, symbol).pack(side="right")

        tk.Label(
            card,
            text=str(value),
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 30, "bold")
        ).pack(anchor="w", pady=(10, 5))

        tk.Label(
            card,
            text=description,
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 10),
            wraplength=180,
            justify="left"
        ).pack(anchor="w")

def bar_chart(parent, data, color=PRIMARY):

    data = list(data)

    if not data:

        tk.Label(
            parent,
            text="No records available.",
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 11)
        ).pack(pady=30)

        return

    maximum = max(
        float(value) for _, value in data
    ) or 1

    for label, value in data:

        row = tk.Frame(parent, bg=WHITE)
        row.pack(fill="x", pady=8)

        tk.Label(
            row,
            text=str(label),
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 11)
        ).pack(side="left")

        tk.Label(
            row,
            text=str(value),
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 11, "bold")
        ).pack(side="right")

        track = tk.Frame(
            parent,
            bg=PRIMARY_LIGHT,
            height=12
        )

        track.pack(fill="x")
        track.pack_propagate(False)

        fill = tk.Frame(track, bg=color)

        fill.place(
            relwidth=float(value) / maximum,
            relheight=1
        )

def status_chart(parent, rows):

    counts = Counter(row[5] for row in rows)

    colors = {
        "Scheduled": PRIMARY,
        "Completed": GREEN,
        "Cancelled": RED
    }

    total = len(rows)

    wrapper = tk.Frame(parent, bg=WHITE)
    wrapper.pack(fill="x", pady=8)

    chart = tk.Canvas(
        wrapper,
        width=190,
        height=190,
        bg=WHITE,
        highlightthickness=0
    )

    chart.pack(side="left", padx=(0, 18))

    chart.create_oval(
        15, 15, 175, 175,
        fill=PRIMARY_LIGHT,
        outline=""
    )

    start = 90

    if total:

        for status, count in counts.items():

            extent = count / total * 360

            if count == total:

                chart.create_oval(
                    15, 15, 175, 175,
                    fill=colors.get(status, MUTED),
                    outline=""
                )

            else:

                chart.create_arc(
                    15, 15, 175, 175,
                    start=start,
                    extent=-extent,
                    fill=colors.get(status, MUTED),
                    outline=""
                )

            start -= extent

    chart.create_oval(
        38, 38, 152, 152,
        fill=WHITE,
        outline=""
    )

    chart.create_text(
        95, 86,
        text=str(total),
        font=(FONT, 28, "bold"),
        fill=TEXT
    )

    chart.create_text(
        95, 112,
        text="Appointments",
        font=(FONT, 10),
        fill=MUTED
    )

    legend = tk.Frame(wrapper, bg=WHITE)
    legend.pack(side="left", fill="both", expand=True)

    statuses = list(colors)

    for status in counts:
        if status not in statuses:
            statuses.append(status)

    for status in statuses:

        item = tk.Frame(legend, bg=WHITE)
        item.pack(fill="x", pady=9)

        tk.Frame(
            item,
            bg=colors.get(status, MUTED),
            width=10,
            height=10
        ).pack(side="left", padx=(0, 8))

        tk.Label(
            item,
            text=status,
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 11)
        ).pack(side="left")

        tk.Label(
            item,
            text=counts.get(status, 0),
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 12, "bold")
        ).pack(side="right")

def calendar_panel(parent, rows, on_select):

    today = date.today()

    state = {
        "year": today.year,
        "month": today.month,
        "selected": today.isoformat()
    }

    booked_dates = {
        str(row[4])[:10]
        for row in rows
        if row[5] != "Cancelled"
    }

    header = tk.Frame(parent, bg=WHITE)
    header.pack(fill="x", pady=(0, 12))

    month_label = tk.Label(
        header,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 13, "bold")
    )

    month_label.pack(side="left")

    days_frame = tk.Frame(parent, bg=WHITE)
    days_frame.pack(fill="x")

    def change_month(direction):

        month = state["month"] + direction
        year = state["year"]

        if month == 13:
            month = 1
            year += 1

        elif month == 0:
            month = 12
            year -= 1

        state["month"] = month
        state["year"] = year

        draw_calendar()

    for text, direction in [("›", 1), ("‹", -1)]:

        tk.Label(
            header,
            text=text,
            bg=PRIMARY_LIGHT,
            fg=PRIMARY,
            font=(FONT, 18, "bold"),
            width=3,
            cursor="hand2"
        ).pack(side="right", padx=3)

        widget = header.winfo_children()[-1]

        widget.bind(
            "<Button-1>",
            lambda event, d=direction: change_month(d)
        )

    def select_day(day):

        selected_date = date(
            state["year"],
            state["month"],
            day
        ).isoformat()

        state["selected"] = selected_date

        draw_calendar()
        on_select(selected_date)

    def draw_calendar():

        for widget in days_frame.winfo_children():
            widget.destroy()

        year = state["year"]
        month = state["month"]

        month_label.configure(
            text=f"{calendar.month_name[month]} {year}"
        )

        for column, weekday in enumerate(
            ["M", "T", "W", "T", "F", "S", "S"]
        ):

            days_frame.grid_columnconfigure(
                column,
                weight=1,
                uniform="days"
            )

            tk.Label(
                days_frame,
                text=weekday,
                bg=WHITE,
                fg=MUTED,
                font=(FONT, 10, "bold")
            ).grid(
                row=0,
                column=column,
                pady=8
            )

        weeks = calendar.monthcalendar(year, month)

        for row_index, week in enumerate(weeks, start=1):

            for column, day in enumerate(week):

                if day == 0:
                    continue

                current = date(
                    year, month, day
                ).isoformat()

                selected = current == state["selected"]

                background = (
                    PRIMARY if selected
                    else PRIMARY_LIGHT
                    if current == today.isoformat()
                    else WHITE
                )

                foreground = (
                    WHITE if selected else TEXT
                )

                cell = tk.Frame(
                    days_frame,
                    bg=background,
                    cursor="hand2"
                )

                cell.grid(
                    row=row_index,
                    column=column,
                    sticky="nsew",
                    padx=2,
                    pady=2
                )

                number = tk.Label(
                    cell,
                    text=str(day),
                    bg=background,
                    fg=foreground,
                    font=(FONT, 11),
                    cursor="hand2"
                )

                number.pack(pady=(6, 0))

                dot = tk.Label(
                    cell,
                    text="●" if current in booked_dates else " ",
                    bg=background,
                    fg=WHITE if selected else PRIMARY,
                    font=(FONT, 6)
                )

                dot.pack(pady=(0, 3))

                for widget in (cell, number, dot):

                    widget.bind(
                        "<Button-1>",
                        lambda event, d=day: select_day(d)
                    )

    draw_calendar()

    tk.Label(
        parent,
        text="●  Appointment recorded",
        bg=WHITE,
        fg=PRIMARY,
        font=(FONT, 10)
    ).pack(anchor="w", pady=(12, 0))
import tkinter as tk
from tkinter import ttk
from datetime import date
import calendar
from collections import Counter

BG = "#F3F7F7"
WHITE = "#FFFFFF"
NAVY = "#172D38"
TEXT = "#263D48"
MUTED = "#71838D"
TEAL = "#168B85"
TEAL_LIGHT = "#E5F4F1"
BLUE = "#719FD2"
BLUE_LIGHT = "#EAF1FA"
BORDER = "#DFE8EB"
GREEN = "#29966B"
ORANGE = "#C88A35"
RED = "#C85B5B"

FONT = "Helvetica"


def configure_theme(root):

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        ".",
        font=(FONT, 11),
        background=WHITE,
        foreground=TEXT
    )

    style.configure(
        "TEntry",
        fieldbackground="#F8FAFC",
        foreground=TEXT,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        insertcolor=TEXT,
        padding=8
    )

    style.map(
        "TEntry",
        bordercolor=[("focus", TEAL)]
    )

    style.configure(
        "TCombobox",
        fieldbackground="#F8FAFC",
        background=WHITE,
        foreground=TEXT,
        arrowcolor=TEAL,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=8
    )

    style.map(
        "TCombobox",
        fieldbackground=[
            ("readonly", "#F8FAFC"),
            ("disabled", "#EDF1F4")
        ],
        foreground=[
            ("readonly", TEXT),
            ("disabled", MUTED)
        ],
        selectbackground=[("readonly", "#F8FAFC")],
        selectforeground=[("readonly", TEXT)]
    )

    root.option_add(
        "*TCombobox*Listbox.background", WHITE
    )

    root.option_add(
        "*TCombobox*Listbox.foreground", TEXT
    )

    root.option_add(
        "*TCombobox*Listbox.selectBackground",
        TEAL_LIGHT
    )

    root.option_add(
        "*TCombobox*Listbox.selectForeground",
        NAVY
    )

    style.configure(
        "Treeview",
        background=WHITE,
        fieldbackground=WHITE,
        foreground=TEXT,
        rowheight=36,
        borderwidth=0,
        relief="flat"
    )

    style.configure(
        "Treeview.Heading",
        background="#EAF1F3",
        foreground=NAVY,
        font=(FONT, 10, "bold"),
        padding=(8, 10),
        relief="flat",
        borderwidth=0
    )

    style.map(
        "Treeview",
        background=[("selected", TEAL_LIGHT)],
        foreground=[("selected", NAVY)]
    )

    style.map(
        "Treeview.Heading",
        background=[("active", "#DDE9EC")]
    )

    style.configure(
        "Primary.TButton",
        background=TEAL,
        foreground=WHITE,
        padding=(15, 10),
        font=(FONT, 10, "bold"),
        borderwidth=0,
        relief="flat"
    )

    style.map(
        "Primary.TButton",
        background=[
            ("disabled", "#B5C9C8"),
            ("active", "#10736E")
        ],
        foreground=[("disabled", WHITE)]
    )

    style.configure(
        "Secondary.TButton",
        background=TEAL_LIGHT,
        foreground=NAVY,
        padding=(15, 10),
        borderwidth=0,
        relief="flat"
    )

    style.map(
        "Secondary.TButton",
        background=[("active", "#D4EAE6")]
    )

    style.configure(
        "TScrollbar",
        background="#C8D7DB",
        troughcolor=BG,
        bordercolor=BG,
        lightcolor="#C8D7DB",
        darkcolor="#C8D7DB",
        arrowcolor=MUTED,
        borderwidth=0
    )

    style.configure(
        "TCheckbutton",
        background=WHITE,
        foreground=TEXT
    )


def draw_icon(parent, name, color=TEAL, bg=WHITE):

    icon = tk.Canvas(
        parent,
        width=26,
        height=26,
        bg=bg,
        highlightthickness=0
    )

    def line(*points):
        icon.create_line(
            *points,
            fill=color,
            width=1.8,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND
        )

    def rectangle(x1, y1, x2, y2):
        icon.create_rectangle(
            x1, y1, x2, y2,
            outline=color,
            width=1.7
        )

    def circle(x1, y1, x2, y2):
        icon.create_oval(
            x1, y1, x2, y2,
            outline=color,
            width=1.7
        )

    if name == "dashboard":

        rectangle(4, 4, 11, 11)
        rectangle(15, 4, 22, 11)
        rectangle(4, 15, 11, 22)
        rectangle(15, 15, 22, 22)

    elif name == "patients":

        circle(8, 3, 16, 11)

        icon.create_arc(
            3, 12, 21, 27,
            start=0,
            extent=180,
            outline=color,
            width=1.8,
            style="arc"
        )

    elif name == "staff":

        circle(4, 3, 12, 11)
        circle(15, 5, 22, 12)

        line(2, 22, 2, 17, 6, 14, 12, 14, 16, 18, 16, 22)
        line(19, 15, 23, 18, 23, 22)

    elif name == "calendar":

        rectangle(3, 6, 23, 23)
        line(3, 11, 23, 11)
        line(8, 3, 8, 9)
        line(18, 3, 18, 9)

        rectangle(8, 15, 11, 18)
        rectangle(15, 15, 18, 18)

    elif name == "services":

        rectangle(3, 6, 23, 22)
        line(9, 6, 9, 3, 17, 3, 17, 6)
        line(9, 14, 17, 14)
        line(13, 10, 13, 18)

    elif name == "reports":

        line(3, 3, 3, 23, 24, 23)
        rectangle(7, 14, 11, 22)
        rectangle(14, 9, 18, 22)
        rectangle(21, 4, 24, 22)

    elif name == "records":

        rectangle(5, 3, 21, 23)
        line(9, 9, 17, 9)
        line(9, 14, 17, 14)
        line(9, 19, 15, 19)

    elif name == "accounts":

        circle(9, 3, 17, 11)
        rectangle(5, 14, 21, 23)
        line(9, 18, 17, 18)

    elif name == "add":

        circle(3, 3, 23, 23)
        line(8, 13, 18, 13)
        line(13, 8, 13, 18)

    elif name == "logout":

        line(12, 4, 4, 4, 4, 22, 12, 22)
        line(10, 13, 23, 13)
        line(18, 8, 23, 13, 18, 18)

    elif name == "clock":

        circle(3, 3, 23, 23)
        line(13, 7, 13, 13, 18, 16)

    elif name == "check":

        circle(3, 3, 23, 23)
        line(8, 13, 12, 17, 19, 9)

    else:

        circle(4, 4, 22, 22)

    return icon


def metric_cards(parent, items):

    row = tk.Frame(parent, bg=BG)
    row.pack(fill="x", pady=(0, 18))

    for index, item in enumerate(items):

        title, value, description, icon_name = item

        row.columnconfigure(
            index,
            weight=1,
            uniform="metrics"
        )

        card = tk.Frame(
            row,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=16,
            pady=14
        )

        card.grid(
            row=0,
            column=index,
            sticky="nsew",
            padx=(0, 10)
        )

        draw_icon(
            card,
            icon_name
        ).pack(anchor="w")

        tk.Label(
            card,
            text=title,
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 10)
        ).pack(anchor="w", pady=(8, 3))

        tk.Label(
            card,
            text=str(value),
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 27, "bold")
        ).pack(anchor="w")

        tk.Label(
            card,
            text=description,
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 9),
            wraplength=160,
            justify="left"
        ).pack(anchor="w", pady=(6, 0))


def bar_chart(parent, rows, color=TEAL):

    rows = [tuple(row) for row in rows]

    if not rows:
        tk.Label(
            parent,
            text="No recorded activity.",
            bg=WHITE,
            fg=MUTED
        ).pack(anchor="w", pady=12)

        return

    maximum = max(
        [float(row[1]) for row in rows] + [1]
    )

    for name, value in rows:

        label_row = tk.Frame(parent, bg=WHITE)
        label_row.pack(fill="x", pady=(10, 5))

        tk.Label(
            label_row,
            text=str(name),
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 10)
        ).pack(side="left")

        tk.Label(
            label_row,
            text=str(value),
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 11, "bold")
        ).pack(side="right")

        track = tk.Frame(
            parent,
            bg="#EDF2F4",
            height=12
        )

        track.pack(fill="x", pady=(0, 6))

        tk.Frame(
            track,
            bg=color
        ).place(
            relwidth=float(value) / maximum,
            relheight=1
        )


def status_chart(parent, rows):

    counts = {
        str(status): int(count)
        for status, count in rows
    }

    colors = {
        "Scheduled": BLUE,
        "Completed": GREEN,
        "Cancelled": RED
    }

    for status in colors:
        counts.setdefault(status, 0)

    total = sum(counts.values())

    canvas = tk.Canvas(
        parent,
        width=220,
        height=170,
        bg=WHITE,
        highlightthickness=0
    )

    canvas.pack()

    canvas.create_oval(
        40, 15, 180, 155,
        outline="#E8EEF1",
        width=22
    )

    start = 90

    if total:

        for status, count in counts.items():

            if count == 0:
                continue

            extent = count / total * 360
            color = colors.get(status, ORANGE)

            if count == total:

                canvas.create_oval(
                    40, 15, 180, 155,
                    outline=color,
                    width=22
                )

            else:

                canvas.create_arc(
                    40, 15, 180, 155,
                    start=start,
                    extent=-extent,
                    style="arc",
                    outline=color,
                    width=22
                )

            start -= extent

    canvas.create_text(
        110, 76,
        text=str(total),
        fill=NAVY,
        font=(FONT, 26, "bold")
    )

    canvas.create_text(
        110, 101,
        text="Appointments",
        fill=MUTED,
        font=(FONT, 10)
    )

    for status, count in counts.items():

        row = tk.Frame(parent, bg=WHITE)
        row.pack(fill="x", pady=3)

        tk.Frame(
            row,
            width=10,
            height=10,
            bg=colors.get(status, ORANGE)
        ).pack(side="left", padx=(0, 8))

        tk.Label(
            row,
            text=status,
            bg=WHITE,
            fg=TEXT
        ).pack(side="left")

        tk.Label(
            row,
            text=str(count),
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 10, "bold")
        ).pack(side="right")


def monthly_chart(parent, appointments):

    today = date.today()

    months = []

    for offset in range(5, -1, -1):

        month_index = (
            today.year * 12 + today.month - 1 - offset
        )

        year, month = divmod(month_index, 12)

        months.append((year, month + 1))

    counts = Counter(
        str(row[4])[:7]
        for row in appointments
    )

    values = [
        counts[f"{year:04d}-{month:02d}"]
        for year, month in months
    ]

    canvas = tk.Canvas(
        parent,
        height=205,
        bg=WHITE,
        highlightthickness=0
    )

    canvas.pack(fill="x")

    def render(event=None):

        canvas.delete("all")

        width = max(canvas.winfo_width(), 250)
        step = (width - 35) / 6
        maximum = max(values + [1])

        canvas.create_line(
            15, 165, width - 10, 165,
            fill=BORDER
        )

        for index, value in enumerate(values):

            x = 18 + index * step
            bar_width = step * 0.55
            height = value / maximum * 125

            canvas.create_rectangle(
                x, 35,
                x + bar_width, 165,
                fill=BLUE_LIGHT,
                outline=""
            )

            if value:

                canvas.create_rectangle(
                    x, 165 - height,
                    x + bar_width, 165,
                    fill=BLUE,
                    outline=""
                )

            canvas.create_text(
                x + bar_width / 2,
                165 - height - 12,
                text=str(value),
                fill=NAVY,
                font=(FONT, 10, "bold")
            )

            month = months[index][1]

            canvas.create_text(
                x + bar_width / 2,
                184,
                text=calendar.month_abbr[month],
                fill=MUTED,
                font=(FONT, 10)
            )

    canvas.bind("<Configure>", render)


def calendar_panel(parent, appointments, on_select):

    today = date.today()

    state = {
        "year": today.year,
        "month": today.month
    }

    container = tk.Frame(parent, bg=WHITE)
    container.pack(fill="x")

    controls = tk.Frame(container, bg=WHITE)
    controls.pack(fill="x", pady=(0, 10))

    month_label = tk.Label(
        controls,
        bg=WHITE,
        fg=NAVY,
        font=(FONT, 12, "bold")
    )

    month_label.pack(side="left")

    days = tk.Frame(container, bg=WHITE)
    days.pack(fill="x")

    booking_dates = Counter(
        str(row[4])[:10]
        for row in appointments
        if row[5] != "Cancelled"
    )

    def change_month(direction):

        state["month"] += direction

        if state["month"] == 13:
            state["month"] = 1
            state["year"] += 1

        elif state["month"] == 0:
            state["month"] = 12
            state["year"] -= 1

        render()

    ttk.Button(
        controls,
        text=">",
        width=3,
        command=lambda: change_month(1)
    ).pack(side="right")

    ttk.Button(
        controls,
        text="<",
        width=3,
        command=lambda: change_month(-1)
    ).pack(side="right", padx=4)

    def render():

        for widget in days.winfo_children():
            widget.destroy()

        year = state["year"]
        month = state["month"]

        month_label.configure(
            text=f"{calendar.month_name[month]} {year}"
        )

        for column, label in enumerate(
            ("M", "T", "W", "T", "F", "S", "S")
        ):

            days.columnconfigure(column, weight=1)

            tk.Label(
                days,
                text=label,
                bg=WHITE,
                fg=MUTED
            ).grid(
                row=0,
                column=column,
                pady=5
            )

        weeks = calendar.monthcalendar(year, month)

        for row_index, week in enumerate(weeks, 1):

            for column, day in enumerate(week):

                if day == 0:
                    continue

                selected_date = date(year, month, day)
                date_text = selected_date.isoformat()

                has_booking = booking_dates[date_text] > 0

                cell = tk.Label(
                    days,
                    text=str(day) + (
                        "\n•" if has_booking else "\n"
                    ),
                    bg=TEAL_LIGHT if selected_date == today
                    else WHITE,
                    fg=TEAL if has_booking else TEXT,
                    font=(FONT, 10),
                    cursor="hand2",
                    pady=4
                )

                cell.grid(
                    row=row_index,
                    column=column,
                    sticky="nsew",
                    padx=1,
                    pady=1
                )

                cell.bind(
                    "<Button-1>",
                    lambda event, d=date_text: on_select(d)
                )

    render()

import tkinter as tk
from tkinter import ttk, messagebox
import calendar
from datetime import date

# Dashboard colours
BG = "#F4F7FB"
WHITE = "#FFFFFF"
NAVY = "#162C46"
MUTED = "#69798C"
TEAL = "#0D9488"
BORDER = "#E2E8F0"


def label(parent, text, size=11, bold=False,
          color=NAVY, bg=WHITE, **kwargs):

    return tk.Label(
        parent,
        text=text,
        font=("Helvetica", size,
              "bold" if bold else "normal"),
        fg=color,
        bg=bg,
        **kwargs
    )


def heading(parent, title, description=""):

    label(
        parent, title, 20, True, bg=BG
    ).pack(anchor="w", pady=(0, 4))

    if description:
        label(
            parent, description, 10,
            color=MUTED, bg=BG
        ).pack(anchor="w", pady=(0, 18))


def panel(parent):
    outer = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    outer.pack(fill="x", pady=(0, 14))

    body = tk.Frame(outer, bg=WHITE)
    body.pack(fill="both", expand=True,
              padx=18, pady=16)

    return body


def section(parent, title):

    body = panel(parent)

    label(
        body, title, 13, True
    ).pack(anchor="w", pady=(0, 8))

    return body


def button(parent, text, command, primary=False):

    background = TEAL if primary else "#EAF1F7"
    foreground = WHITE if primary else NAVY

    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=background,
        fg=foreground,
        activebackground=background,
        activeforeground=foreground,
        relief="flat",
        cursor="hand2",
        font=("Helvetica", 10, "bold"),
        padx=13,
        pady=9,
        bd=0
    )


def field(parent, title):

    label(
        parent, title, 10, color=MUTED
    ).pack(anchor="w", pady=(8, 3))

    entry = ttk.Entry(parent, width=36)
    entry.pack(anchor="w", fill="x")

    return entry


def combo(parent, title, choices):
    """
    choices = [(id, name), ...]
    Returns dropdown and ID lookup dictionary.
    """

    label(
        parent, title, 10, color=MUTED
    ).pack(anchor="w", pady=(8, 3))

    options = {
        f"{item[1]} (ID {item[0]})": item[0]
        for item in choices
    }

    dropdown = ttk.Combobox(
        parent,
        values=list(options),
        state="readonly"
    )
    dropdown.pack(anchor="w", fill="x")

    if options:
        dropdown.current(0)

    return dropdown, options


def table(parent, columns, rows, height=11):

    container = tk.Frame(parent, bg=WHITE)
    container.pack(
        fill="both", expand=True, pady=(8, 0)
    )

    tree = ttk.Treeview(
        container,
        columns=columns,
        show="headings",
        height=height,
        selectmode="browse"
    )

    for column in columns:
        tree.heading(column, text=column)
        tree.column(
            column,
            width=140,
            minwidth=85,
            stretch=True
        )

    for row in rows:
        tree.insert("", "end", values=row)

    scrollbar = ttk.Scrollbar(
        container,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(
        yscrollcommand=scrollbar.set
    )

    tree.pack(
        side="left", fill="both", expand=True
    )
    scrollbar.pack(side="right", fill="y")

    return tree


def selected_id(tree):

    selection = tree.selection()

    if not selection:
        raise ValueError(
            "Please select a row from the table."
        )

    return int(
        tree.item(selection[0], "values")[0]
    )


def action(callback, refresh=None):
    """
    Run a business operation and show feedback.
    """

    try:
        result = callback()

        messagebox.showinfo(
            "Success",
            "Your changes were saved successfully."
        )

        if refresh:
            refresh()

        return result

    except (ValueError, PermissionError) as error:
        messagebox.showwarning(
            "Cannot Complete Action",
            str(error)
        )

    except Exception as error:
        messagebox.showerror(
            "Unexpected Error",
            str(error)
        )


def cards(parent, items):
    """
    items = [("Patients", 25), ...]
    """

    row = tk.Frame(parent, bg=BG)
    row.pack(fill="x", pady=(0, 15))

    for title, value in items:

        card = tk.Frame(
            row,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        label(
            card, title.upper(), 9, color=MUTED
        ).pack(anchor="w", padx=15, pady=(13, 5))

        label(
            card, str(value), 22, True
        ).pack(anchor="w", padx=15, pady=(0, 14))


def bar_chart(parent, items):
    """
    Draw a simple chart using Tkinter Canvas.
    """

    canvas = tk.Canvas(
        parent,
        height=190,
        bg=WHITE,
        highlightthickness=0
    )
    canvas.pack(fill="x", pady=(5, 8))

    values = [
        max(0, int(value))
        for name, value in items
    ]

    maximum = max(values + [1])

    def draw(event=None):

        canvas.delete("all")

        width = max(400, canvas.winfo_width())
        count = max(1, len(items))
        slot = (width - 35) / count

        for index, (name, value) in enumerate(items):

            left = 20 + index * slot + slot * 0.18
            right = 20 + (index + 1) * slot - slot * 0.18

            bar_height = 125 * max(
                0, int(value)
            ) / maximum

            canvas.create_rectangle(
                left, 148 - bar_height,
                right, 148,
                fill=TEAL,
                outline=""
            )

            canvas.create_text(
                (left + right) / 2,
                138 - bar_height,
                text=str(value),
                fill=NAVY
            )

            canvas.create_text(
                (left + right) / 2,
                165,
                text=str(name)[:14],
                fill=MUTED
            )

    canvas.bind("<Configure>", draw)

    return canvas


def calendar_overview(parent, appointment_rows):
    """
    Display this month's appointments.

    Appointment row format:
    (ID, Patient, Doctor, Service, Date, Status, ...)
    """

    today = date.today()
    year = today.year
    month = today.month

    counts = {}

    for row in appointment_rows:

        if row[5] == "Booked":
            appointment_day = str(row[4])[:10]

            counts[appointment_day] = (
                counts.get(appointment_day, 0) + 1
            )

    label(
        parent,
        today.strftime("%B %Y"),
        13,
        True
    ).pack(anchor="w", pady=8)

    grid = tk.Frame(parent, bg=WHITE)
    grid.pack(fill="x", pady=10)

    weekdays = [
        "Mon", "Tue", "Wed", "Thu",
        "Fri", "Sat", "Sun"
    ]

    for col, name in enumerate(weekdays):
        label(
            grid, name, 9, True, color=MUTED
        ).grid(row=0, column=col, padx=8, pady=6)

    weeks = calendar.monthcalendar(year, month)

    for row_number, week in enumerate(weeks, start=1):

        for col, day in enumerate(week):

            if day == 0:
                continue

            key = f"{year:04d}-{month:02d}-{day:02d}"
            count = counts.get(key, 0)

            display = (
                f"{day}\n{count} booked"
                if count else str(day)
            )

            label(
                grid,
                display,
                9,
                color=TEAL if count else NAVY,
                justify="center"
            ).grid(
                row=row_number,
                column=col,
                padx=8,
                pady=6
            )
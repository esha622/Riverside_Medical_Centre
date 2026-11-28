import tkinter as tk

from pages.design import (
    BG, WHITE, PRIMARY,
    PRIMARY_LIGHT, TEXT, MUTED,
    FONT, icon, metric_cards
)

from pages.common import (
    heading, section, note,
    button, shortcuts, split,
    get_appointments,
    upcoming, appointment_table,
    appointment_browser,
    booking_page,
    cancel_appointment,
    schedule_panel,
    view_consultation
)


SECTIONS = (
    "Overview",
    "Book Appointment",
    "My Appointments",
    "My Records",
    "Profile"
)


def show_patient(
    parent,
    user,
    logic,
    section_name,
    refresh
):

    rows = get_appointments(
        logic,
        user
    )

    if section_name == "Overview":

        overview(
            parent,
            user,
            rows
        )

    elif section_name == "Book Appointment":

        heading(
            parent,
            "Book an appointment",
            "Choose a healthcare professional "
            "and medical service."
        )

        booking_page(
            parent,
            user,
            logic,
            refresh
        )

    elif section_name == "My Appointments":

        heading(
            parent,
            "My appointments",
            "Review your upcoming appointments "
            "and appointment history."
        )

        appointment_browser(
            parent,
            rows,
            lambda appointment_id:
                cancel_appointment(
                    logic,
                    user,
                    appointment_id,
                    refresh
                )
        )

    elif section_name == "My Records":

        records_page(
            parent,
            user,
            logic,
            rows
        )

    elif section_name == "Profile":

        profile_page(
            parent,
            user
        )

def overview(parent, user, rows):

    hero = tk.Frame(
        parent,
        bg=PRIMARY,
        padx=25,
        pady=24
    )

    hero.pack(fill="x", pady=(0, 18))

    tk.Label(
        hero,
        text=f'Welcome back, {user["name"]}',
        bg=PRIMARY,
        fg=WHITE,
        font=(FONT, 26, "bold")
    ).pack(anchor="w")

    tk.Label(
        hero,
        text=(
            "Manage your appointments and access "
            "your personal healthcare records."
        ),
        bg=PRIMARY,
        fg="#E1E1FF",
        font=(FONT, 12),
        wraplength=750,
        justify="left"
    ).pack(anchor="w", pady=(8, 15))

    app = parent.winfo_toplevel().riverside_app

    book_button = tk.Label(
        hero,
        text="+ Book appointment",
        bg=WHITE,
        fg=PRIMARY,
        font=(FONT, 11, "bold"),
        padx=18,
        pady=11,
        cursor="hand2",
        takefocus=True
    )

    book_button.pack(anchor="w")

    book_button.bind(
        "<Button-1>",
        lambda event: app.show_page(
            "Book Appointment"
        )
    )

    book_button.bind(
        "<Return>",
        lambda event: app.show_page(
            "Book Appointment"
        )
    )

    future = upcoming(rows)

    completed = sum(
        row[5] == "Completed"
        for row in rows
    )

    cancelled = sum(
        row[5] == "Cancelled"
        for row in rows
    )

    metric_cards(
        parent,
        [
            (
                "Upcoming appointments",
                len(future),
                "Your future scheduled visits",
                "calendar"
            ),
            (
                "Completed appointments",
                completed,
                "Your previous completed visits",
                "check"
            ),
            (
                "Cancelled appointments",
                cancelled,
                "Your cancelled bookings",
                "cancel"
            )
        ]
    )

    next_body = section(
        parent,
        "Your next appointment"
    )

    if future:

        row = future[0]

        card = tk.Frame(
            next_body,
            bg=PRIMARY_LIGHT,
            padx=18,
            pady=18
        )

        card.pack(fill="x")

        icon(
            card,
            "medical",
            size=55
        ).pack(side="left", padx=(0, 18))

        details = tk.Frame(
            card,
            bg=PRIMARY_LIGHT
        )

        details.pack(
            side="left",
            fill="x",
            expand=True
        )

        tk.Label(
            details,
            text=row[2],
            bg=PRIMARY_LIGHT,
            fg=TEXT,
            font=(FONT, 18, "bold")
        ).pack(anchor="w")

        tk.Label(
            details,
            text=row[3],
            bg=PRIMARY_LIGHT,
            fg=MUTED,
            font=(FONT, 12)
        ).pack(anchor="w", pady=4)

        tk.Label(
            details,
            text=f"Date and time: {row[4]}",
            bg=PRIMARY_LIGHT,
            fg=PRIMARY,
            font=(FONT, 12, "bold")
        ).pack(anchor="w")

    else:

        note(
            next_body,
            "You do not have any upcoming appointments."
        )

        button(
            next_body,
            "Book an appointment",
            lambda: app.show_page(
                "Book Appointment"
            )
        ).pack(anchor="w")

    schedule_panel(
        parent,
        rows
    )

    history = section(
        parent,
        "Recent appointment history"
    )

    recent = sorted(
        rows,
        key=lambda row: str(row[4]),
        reverse=True
    )

    appointment_table(
        history,
        recent[:6],
        height=6
    )

def records_page(parent, user, logic, rows):

    heading(
        parent,
        "My consultation records",
        "Review the outcomes of your "
        "completed appointments."
    )

    body = section(
        parent,
        "Completed consultations"
    )

    completed = [
        row for row in rows
        if row[5] == "Completed"
    ]

    tree = appointment_table(
        body,
        completed,
        height=8
    )

    note(
        body,
        "Select a completed appointment "
        "to view its saved consultation record."
    )

    button(
        body,
        "View consultation record",
        lambda: view_consultation(
            logic,
            user,
            tree
        )
    ).pack(anchor="w", pady=12)

def profile_page(parent, user):

    heading(
        parent,
        "My profile",
        "View your registered account information."
    )

    body = section(
        parent,
        "Personal account"
    )

    initials = "".join(
        word[0]
        for word in user["name"].split()[:2]
    ).upper()

    tk.Label(
        body,
        text=initials,
        bg=PRIMARY_LIGHT,
        fg=PRIMARY,
        font=(FONT, 28, "bold"),
        width=4,
        height=2
    ).pack(anchor="w", pady=(0, 18))

    details = [
        ("Full name", user["name"]),
        ("Account role", user["role"]),
        ("Patient ID", user.get("patient_id", "")),
        ("Account ID", user["id"])
    ]

    for title, value in details:

        item = tk.Frame(
            body,
            bg="#F8F9FD",
            padx=15,
            pady=12
        )

        item.pack(fill="x", pady=5)

        tk.Label(
            item,
            text=title,
            bg="#F8F9FD",
            fg=MUTED,
            font=(FONT, 10)
        ).pack(anchor="w")

        tk.Label(
            item,
            text=str(value),
            bg="#F8F9FD",
            fg=TEXT,
            font=(FONT, 13, "bold")
        ).pack(anchor="w", pady=(4, 0))

    note(
        body,
        "Please contact reception if your "
        "registered personal information "
        "needs to be updated."
    )
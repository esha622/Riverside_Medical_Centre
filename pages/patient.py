import tkinter as tk
from tkinter import messagebox

from pages.common import (
    heading, section,
    button, table, selected,
    run, welcome, shortcuts,
    split, note, upcoming,
    appointment_table,
    appointment_browser,
    booking_form,
    parse_datetime
)

from pages.design import (
    WHITE, NAVY, MUTED,
    TEAL, TEAL_LIGHT,
    FONT, metric_cards
)


SECTIONS = (
    "Overview",
    "Book Appointment",
    "My Appointments",
    "My Records",
    "Services"
)


def show_patient(
    parent,
    user,
    logic,
    section_name,
    refresh
):

    rows = logic.list_appointments(user)

    if section_name == "Overview":

        overview(
            parent,
            user,
            logic,
            rows
        )

    elif section_name == "Book Appointment":

        heading(
            parent,
            "Book an appointment",
            "Choose your doctor and medical service."
        )

        booking_form(
            parent,
            user,
            logic,
            refresh,
            patient_required=False
        )

    elif section_name == "My Appointments":

        heading(
            parent,
            "My appointments",
            "View and manage your personal appointments."
        )

        appointment_browser(
            parent,
            rows,
            lambda identifier: run(
                lambda: logic.cancel(user, identifier),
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

    elif section_name == "Services":

        heading(
            parent,
            "Available medical services",
            "Explore services offered by Riverside Medical Centre."
        )

        services_page(
            parent,
            user,
            logic
        )


def overview(parent, user, logic, rows):

    future = upcoming(rows)

    completed = [
        row for row in rows
        if row[5] == "Completed"
    ]

    welcome(
        parent,
        user["name"],
        "Welcome to your personal healthcare portal."
    )

    metric_cards(
        parent,
        [
            (
                "Upcoming visits",
                len(future),
                "Your future appointments",
                "calendar"
            ),
            (
                "Completed visits",
                len(completed),
                "Your completed appointments",
                "check"
            ),
            (
                "Total appointments",
                len(rows),
                "Your appointment history",
                "records"
            )
        ]
    )

    shortcuts(
        parent,
        [
            ("Book an appointment", "Book Appointment"),
            ("My appointments", "My Appointments"),
            ("My records", "My Records")
        ]
    )

    left, right = split(parent)

    next_visit = section(
        left,
        "Your next appointment"
    )

    if future:

        row = future[0]

        when = parse_datetime(row[4])

        tk.Label(
            next_visit,
            text=row[3],
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 19, "bold"),
            wraplength=320,
            justify="left"
        ).pack(anchor="w", pady=(6, 12))

        tk.Label(
            next_visit,
            text=when.strftime("%A, %d %B %Y"),
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 12)
        ).pack(anchor="w", pady=4)

        tk.Label(
            next_visit,
            text=when.strftime("%H:%M"),
            bg=WHITE,
            fg=TEAL,
            font=(FONT, 24, "bold")
        ).pack(anchor="w", pady=4)

        note(
            next_visit,
            f"Healthcare professional: {row[2]}"
        )

        tk.Label(
            next_visit,
            text=row[5],
            bg=TEAL_LIGHT,
            fg=TEAL,
            padx=12,
            pady=5,
            font=(FONT, 10, "bold")
        ).pack(anchor="w", pady=8)

        button(
            next_visit,
            "Manage appointment",
            lambda: parent.navigate(
                "My Appointments"
            ),
            False
        ).pack(anchor="w", pady=8)

    else:

        note(
            next_visit,
            "You do not have any upcoming appointments."
        )

        button(
            next_visit,
            "Book your next visit",
            lambda: parent.navigate(
                "Book Appointment"
            )
        ).pack(anchor="w", pady=10)

    services = section(
        right,
        "Explore medical services"
    )

    for row in logic.list_services(user)[:4]:

        tk.Label(
            services,
            text=row[1],
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 12, "bold"),
            wraplength=250
        ).pack(anchor="w", pady=(8, 3))

        note(
            services,
            f"Listed fee: £{float(row[2]):.2f}"
        )

    button(
        services,
        "View all services",
        lambda: parent.navigate("Services"),
        False
    ).pack(anchor="w", pady=8)

    history = section(
        parent,
        "Recent appointment history"
    )

    ordered = sorted(
        rows,
        key=lambda row: parse_datetime(row[4]),
        reverse=True
    )

    table(
        history,
        ("ID", "Doctor", "Service", "Date / Time", "Status"),
        [
            (
                row[0],
                row[2],
                row[3],
                row[4],
                row[5]
            )
            for row in ordered[:6]
        ]
    )


def records_page(parent, user, logic, rows):

    heading(
        parent,
        "My consultation records",
        "Review the outcomes of your completed appointments."
    )

    completed = [
        row for row in rows
        if row[5] == "Completed"
    ]

    body = section(
        parent,
        "Completed consultations"
    )

    tree = table(
        body,
        ("ID", "Doctor", "Service", "Date / Time"),
        [
            (
                row[0],
                row[2],
                row[3],
                row[4]
            )
            for row in completed
        ]
    )

    details = section(
        parent,
        "Consultation outcome"
    )

    result = tk.Label(
        details,
        text="Select a completed consultation.",
        bg=WHITE,
        fg=NAVY,
        justify="left",
        wraplength=650,
        font=(FONT, 12)
    )

    result.pack(anchor="w", pady=12)

    def view():

        try:

            identifier = int(
                selected(tree)[0]
            )

            record = logic.view_record(
                user,
                identifier
            )

            if not record:

                result.configure(
                    text="No consultation outcome is available."
                )

                return

            result.configure(
                text=(
                    f"Outcome\n{record[1]}"
                    "\n\nFollow-up required\n"
                    f"{'Yes' if record[2] else 'No'}"
                )
            )

        except (ValueError, PermissionError) as error:

            messagebox.showwarning(
                "Unable to view record",
                str(error)
            )

    button(
        body,
        "View consultation outcome",
        view
    ).pack(anchor="w", pady=10)


def services_page(parent, user, logic):

    services = logic.list_services(user)

    if not services:

        body = section(
            parent,
            "Medical services"
        )

        note(
            body,
            "No services are currently available."
        )

        return

    for service_id, name, fee in services:

        body = section(
            parent,
            name
        )

        tk.Label(
            body,
            text=f"£{float(fee):.2f}",
            bg=WHITE,
            fg=TEAL,
            font=(FONT, 24, "bold")
        ).pack(anchor="w", pady=6)

        note(
            body,
            "Contact the medical centre or book "
            "an appointment through the patient portal."
        )

        button(
            body,
            "Book appointment",
            lambda: parent.navigate(
                "Book Appointment"
            ),
            False
        ).pack(anchor="w", pady=6)
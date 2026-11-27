import tkinter as tk
from datetime import date

from pages.common import (
    heading, section, field,
    button, table, run,
    welcome, shortcuts,
    split, note, upcoming,
    today_rows, appointment_table,
    appointment_browser,
    patient_management,
    booking_form
)

from pages.design import (
    WHITE,
    metric_cards,
    calendar_panel
)


SECTIONS = (
    "Overview",
    "Patients",
    "Book Appointment",
    "Manage Appointments"
)


def show_receptionist(
    parent,
    user,
    logic,
    section_name,
    refresh
):

    if section_name == "Overview":

        overview(parent, user, logic)

    elif section_name == "Patients":

        heading(
            parent,
            "Patient registration",
            "Register new patients and maintain contact details."
        )

        patient_management(
            parent,
            user,
            logic,
            refresh,
            allow_delete=False
        )

    elif section_name == "Book Appointment":

        heading(
            parent,
            "Book an appointment",
            "Select the patient, doctor, service and appointment time."
        )

        booking_form(
            parent,
            user,
            logic,
            refresh,
            patient_required=True
        )

    elif section_name == "Manage Appointments":

        heading(
            parent,
            "Manage appointments",
            "Search, filter and cancel scheduled appointments."
        )

        appointment_browser(
            parent,
            logic.list_appointments(user),
            lambda identifier: run(
                lambda: logic.cancel(user, identifier),
                refresh
            )
        )


def overview(parent, user, logic):

    rows = logic.list_appointments(user)
    patients = logic.list_patients(user)

    today = today_rows(rows)
    future = upcoming(rows)

    welcome(
        parent,
        user["name"],
        "Manage patient registration and the clinic's "
        "daily appointment schedule."
    )

    metric_cards(
        parent,
        [
            (
                "Today's appointments",
                len(today),
                "Appointments dated today",
                "calendar"
            ),
            (
                "Scheduled today",
                sum(
                    row[5] == "Scheduled"
                    for row in today
                ),
                "Today's scheduled visits",
                "clock"
            ),
            (
                "Completed today",
                sum(
                    row[5] == "Completed"
                    for row in today
                ),
                "Today's completed appointments",
                "check"
            ),
            (
                "Registered patients",
                len(patients),
                "Patient directory",
                "patients"
            )
        ]
    )

    shortcuts(
        parent,
        [
            ("+ New appointment", "Book Appointment"),
            ("+ Register patient", "Patients"),
            ("Manage bookings", "Manage Appointments")
        ]
    )

    left, right = split(parent)

    schedule = section(
        left,
        "Reception schedule"
    )

    results = tk.Frame(schedule, bg=WHITE)
    results.pack(fill="x")

    def show_day(selected_date):

        for widget in results.winfo_children():
            widget.destroy()

        note(
            results,
            f"Appointments on {selected_date}"
        )

        daily = [
            row for row in rows
            if str(row[4])[:10] == selected_date
        ]

        daily.sort(
            key=lambda row: str(row[4])
        )

        table(
            results,
            ("Time", "Patient", "Doctor", "Status"),
            [
                (
                    str(row[4])[11:16],
                    row[1],
                    row[2],
                    row[5]
                )
                for row in daily
            ]
        )

    calendar_body = section(
        right,
        "Appointment calendar"
    )

    calendar_panel(
        calendar_body,
        rows,
        show_day
    )

    note(
        calendar_body,
        "Select a date to review the reception schedule."
    )

    show_day(
        date.today().isoformat()
    )

    directory = section(
        parent,
        "Quick patient search"
    )

    search = field(
        directory,
        "Patient name, email or phone"
    )

    search_results = tk.Frame(
        directory,
        bg=WHITE
    )

    search_results.pack(fill="x")

    def search_patients(event=None):

        for widget in search_results.winfo_children():
            widget.destroy()

        if not search.get().strip():

            note(
                search_results,
                "Enter patient details to search."
            )

            return

        table(
            search_results,
            ("ID", "Name", "Email", "Phone", "DOB"),
            logic.list_patients(
                user,
                search.get()
            ),
            height=4
        )

    search.bind(
        "<KeyRelease>",
        search_patients
    )

    search_patients()

    body = section(
        parent,
        "Upcoming scheduled appointments"
    )

    appointment_table(
        body,
        future[:6]
    )
receptionist = show_receptionist
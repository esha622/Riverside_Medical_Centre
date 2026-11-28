import tkinter as tk
from datetime import date

from pages.design import (
    WHITE, PRIMARY, TEXT, MUTED,
    FONT, metric_cards,
    calendar_panel
)

from pages.common import (
    heading, welcome, section,
    note, button, table,
    shortcuts, dropdown,
    get_appointments, get_patients,
    get_doctors,
    today_rows, upcoming,
    patient_directory,
    appointment_browser,
    appointment_table,
    booking_page,
    cancel_appointment,
    schedule_panel
)


SECTIONS = (
    "Overview",
    "Patients",
    "Appointments",
    "Book Appointment",
    "Doctor Availability"
)


def show_receptionist(
    parent,
    user,
    logic,
    section_name,
    refresh
):

    if section_name == "Overview":

        overview(
            parent,
            user,
            logic
        )

    elif section_name == "Patients":

        heading(
            parent,
            "Patient registration",
            "Register new patients and "
            "maintain existing contact details."
        )

        patient_directory(
            parent,
            user,
            logic,
            refresh,
            editable=True,
            deletable=False
        )

    elif section_name == "Appointments":

        heading(
            parent,
            "Appointment management",
            "Search bookings and manage "
            "appointment cancellations."
        )

        rows = get_appointments(
            logic,
            user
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

    elif section_name == "Book Appointment":

        heading(
            parent,
            "Book an appointment",
            "Create a new appointment for "
            "a registered patient."
        )

        booking_page(
            parent,
            user,
            logic,
            refresh
        )

    elif section_name == "Doctor Availability":

        availability_page(
            parent,
            user,
            logic
        )

def overview(parent, user, logic):

    rows = get_appointments(
        logic,
        user
    )

    patients = get_patients(
        logic,
        user
    )

    scheduled = sum(
        row[5] == "Scheduled"
        for row in rows
    )

    cancelled = sum(
        row[5] == "Cancelled"
        for row in rows
    )

    welcome(
        parent,
        user["name"],
        "Manage patient registrations, bookings "
        "and everyday clinic activity."
    )

    metric_cards(
        parent,
        [
            (
                "Today's bookings",
                len(today_rows(rows)),
                "Non-cancelled visits today",
                "calendar"
            ),
            (
                "Registered patients",
                len(patients),
                "Patient directory",
                "patients"
            ),
            (
                "Scheduled visits",
                scheduled,
                "All scheduled appointments",
                "clock"
            ),
            (
                "Cancelled visits",
                cancelled,
                "All cancelled appointments",
                "cancel"
            )
        ]
    )

    shortcuts(
        parent,
        [
            ("+ Register patient", "Patients"),
            ("+ Book appointment", "Book Appointment"),
            ("Doctor availability", "Doctor Availability")
        ]
    )

    schedule_panel(
        parent,
        rows
    )

    body = section(
        parent,
        "Upcoming appointment queue"
    )

    appointment_table(
        body,
        upcoming(rows)[:10],
        height=7
    )

def availability_page(parent, user, logic):

    heading(
        parent,
        "Doctor availability",
        "Review doctors' existing appointments "
        "before creating a new booking."
    )

    rows = get_appointments(
        logic,
        user
    )

    doctors = get_doctors(
        logic,
        user
    )

    body = section(
        parent,
        "Select healthcare professional"
    )

    doctor_names = [
        row[1]
        for row in doctors
    ]

    doctor_box = dropdown(
        body,
        "Healthcare professional",
        ["All doctors"] + doctor_names
    )

    doctor_box.set("All doctors")

    note(
        body,
        "This page displays recorded bookings. "
        "An unbooked time is not confirmation "
        "that a doctor is working at that time."
    )

    calendar_body = section(
        parent,
        "Select a date"
    )

    results = section(
        parent,
        "Doctor appointment schedule"
    )

    current_date = {
        "value": date.today().isoformat()
    }

    def load(selected_date=None):

        if selected_date:

            current_date["value"] = selected_date

        for widget in results.winfo_children()[1:]:
            widget.destroy()

        chosen_doctor = doctor_box.get()

        daily = [
            row for row in rows
            if str(row[4])[:10] == current_date["value"]
            and row[5] != "Cancelled"
            and (
                chosen_doctor == "All doctors"
                or row[2] == chosen_doctor
            )
        ]

        daily.sort(
            key=lambda row: str(row[4])
        )

        note(
            results,
            f"Recorded bookings for "
            f"{current_date['value']}"
        )

        if not daily:

            note(
                results,
                "No recorded appointments "
                "for the selected date and doctor."
            )

            return

        table(
            results,
            (
                "Healthcare professional",
                "Patient",
                "Service",
                "Time",
                "Status"
            ),
            [
                (
                    row[2],
                    row[1],
                    row[3],
                    str(row[4])[11:16],
                    row[5]
                )
                for row in daily
            ],
            height=7
        )

    def draw_calendar(event=None):

        for widget in calendar_body.winfo_children()[1:]:
            widget.destroy()

        chosen = doctor_box.get()

        filtered = [
            row for row in rows
            if chosen == "All doctors"
            or row[2] == chosen
        ]

        calendar_panel(
            calendar_body,
            filtered,
            load
        )

        load()

    doctor_box.bind(
        "<<ComboboxSelected>>",
        draw_calendar
    )

    draw_calendar()
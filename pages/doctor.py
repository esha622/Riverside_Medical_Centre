import tkinter as tk
from tkinter import ttk

from pages.design import (
    WHITE, TEXT, BORDER,
    PRIMARY, FONT,
    metric_cards, status_chart
)

from pages.common import (
    heading, welcome, section,
    field, button, selected,
    note, run, shortcuts,
    today_rows, upcoming,
    get_appointments, get_patients,
    appointment_table,
    appointment_browser,
    patient_directory,
    schedule_panel,
    view_consultation
)


SECTIONS = (
    "Overview",
    "My Appointments",
    "My Patients",
    "Consultation Records"
)


def show_doctor(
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
            logic,
            rows
        )

    elif section_name == "My Appointments":

        heading(
            parent,
            "My appointments",
            "Review and search your assigned appointments."
        )

        appointment_browser(
            parent,
            rows
        )

    elif section_name == "My Patients":

        heading(
            parent,
            "My patients",
            "View patient records associated "
            "with your appointments."
        )

        patient_directory(
            parent,
            user,
            logic,
            refresh,
            editable=False,
            deletable=False
        )

    elif section_name == "Consultation Records":

        consultation_page(
            parent,
            user,
            logic,
            rows,
            refresh
        )

def overview(parent, user, logic, rows):

    welcome(
        parent,
        user["name"],
        "Manage your schedule and provide "
        "connected patient care."
    )

    today = today_rows(rows)
    future = upcoming(rows)

    completed = sum(
        row[5] == "Completed"
        for row in rows
    )

    patients = get_patients(
        logic,
        user
    )

    metric_cards(
        parent,
        [
            (
                "Today's appointments",
                len(today),
                "Non-cancelled visits today",
                "calendar"
            ),
            (
                "Upcoming visits",
                len(future),
                "Future scheduled appointments",
                "clock"
            ),
            (
                "Completed consultations",
                completed,
                "Completed assigned visits",
                "check"
            ),
            (
                "Assigned patients",
                len(patients),
                "Patients linked to your schedule",
                "patients"
            )
        ]
    )

    shortcuts(
        parent,
        [
            ("My schedule", "My Appointments"),
            ("Record consultation", "Consultation Records"),
            ("View patients", "My Patients")
        ]
    )

    schedule_panel(
        parent,
        rows
    )

    body = section(
        parent,
        "Upcoming appointments"
    )

    appointment_table(
        body,
        future[:8],
        height=6
    )

    activity = section(
        parent,
        "My consultation activity"
    )

    status_chart(
        activity,
        rows
    )

def consultation_page(
    parent,
    user,
    logic,
    rows,
    refresh
):

    heading(
        parent,
        "Consultation records",
        "Record consultation outcomes and "
        "review previous patient consultations."
    )

    appointments = section(
        parent,
        "Select an appointment"
    )

    tree = appointment_table(
        appointments,
        rows,
        height=7
    )

    button(
        appointments,
        "View saved consultation",
        lambda: view_consultation(
            logic,
            user,
            tree
        ),
        False
    ).pack(anchor="w", pady=12)

    form = section(
        parent,
        "New consultation record"
    )

    note(
        form,
        "Select a scheduled appointment from "
        "the table before recording the consultation."
    )

    patient_label = tk.Label(
        form,
        text="No appointment selected",
        bg=WHITE,
        fg=PRIMARY,
        font=(FONT, 12, "bold")
    )

    patient_label.pack(
        anchor="w",
        pady=(0, 12)
    )

    def update_selection(event=None):

        try:

            row = selected(tree)

            patient_label.configure(
                text=f"Patient: {row[1]} | "
                     f"Appointment: {row[0]}"
            )

        except ValueError:

            patient_label.configure(
                text="No appointment selected"
            )

    tree.bind(
        "<<TreeviewSelect>>",
        update_selection
    )

    tk.Label(
        form,
        text="Consultation notes",
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 11, "bold")
    ).pack(anchor="w", pady=(8, 5))

    notes = tk.Text(
        form,
        height=6,
        wrap="word",
        bg="#FAFAFD",
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        highlightbackground=BORDER,
        highlightcolor=PRIMARY,
        highlightthickness=1,
        font=(FONT, 12),
        padx=10,
        pady=10
    )

    notes.pack(fill="x")

    outcome = field(
        form,
        "Consultation outcome"
    )

    follow_up = tk.BooleanVar(
        value=False
    )

    ttk.Checkbutton(
        form,
        text="Follow-up appointment required",
        variable=follow_up
    ).pack(anchor="w", pady=12)

    def complete():

        row = selected(tree)

        if row[5] != "Scheduled":

            raise ValueError(
                "Please select a scheduled appointment."
            )

        logic.complete(
            user,
            int(row[0]),
            notes.get("1.0", "end").strip(),
            outcome.get().strip(),
            follow_up.get()
        )

    button(
        form,
        "Complete consultation",
        lambda: run(complete, refresh)
    ).pack(anchor="w", pady=(8, 0))
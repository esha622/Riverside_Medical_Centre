
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from pages.common import (
    heading,
    section,
    field,
    button,
    table,
    selected,
    run,
    welcome,
    shortcuts,
    split,
    note,
    upcoming,
    today_rows,
    appointment_table,
    appointment_browser
)

from pages.design import (
    WHITE,
    TEXT,
    BORDER,
    FONT,
    metric_cards,
    calendar_panel
)

SECTIONS = (
    "Overview",
    "My Appointments",
    "My Patients",
    "Consultation Records"
)

PATIENT_COLUMNS = (
    "ID",
    "Name",
    "Date of Birth",
    "Phone",
    "Email",
    "Registration Date"
)

def show_doctor(
    parent,
    user,
    logic,
    section_name,
    refresh
):

    if section_name == "Overview":

        rows = list(logic.list_appointments(user))

        overview(
            parent,
            user,
            logic,
            rows
        )

    elif section_name == "My Appointments":

        rows = list(logic.list_appointments(user))

        heading(
            parent,
            "My appointments",
            "Review and manage your assigned appointment schedule."
        )

        if not rows:

            body = section(
                parent,
                "Appointment schedule"
            )

            note(
                body,
                "You do not currently have any assigned appointments."
            )

        else:

            appointment_browser(
                parent,
                rows
            )

    elif section_name == "My Patients":

        patient_directory(
            parent,
            user,
            logic
        )

    elif section_name == "Consultation Records":

        rows = list(logic.list_appointments(user))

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
        "Review your schedule and manage patient consultations."
    )
    today = list(today_rows(rows))

    future = list(upcoming(rows))

    future.sort(
        key=lambda row: str(row[4])
    )

    completed = sum(
        1 for row in rows
        if row[5] == "Completed"
    )

    assigned_patients = list(
        logic.list_patients(user)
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
                "Upcoming visits",
                len(future),
                "Future scheduled appointments",
                "clock"
            ),
            (
                "Completed consultations",
                completed,
                "Completed assigned appointments",
                "check"
            ),
            (
                "Assigned patients",
                len(assigned_patients),
                "Patients linked to your appointments",
                "patients"
            )
        ]
    )

    shortcuts(
        parent,
        [
            (
                "My schedule",
                "My Appointments"
            ),
            (
                "Record consultation",
                "Consultation Records"
            ),
            (
                "View patients",
                "My Patients"
            )
        ]
    )


    left, right = split(parent)

    schedule = section(
        left,
        "Daily schedule"
    )

    results = tk.Frame(
        schedule,
        bg=WHITE
    )

    results.pack(
        fill="both",
        expand=True
    )

    def show_day(selected_date):

        selected_date = str(selected_date)[:10]

        for widget in results.winfo_children():

            widget.destroy()

        note(
            results,
            f"Appointments for {selected_date}"
        )

        daily = [
            row for row in rows
            if str(row[4])[:10] == selected_date
        ]

        daily.sort(
            key=lambda row: str(row[4])
        )

        if not daily:

            note(
                results,
                "No appointments scheduled for this date."
            )

            return
        
        daily_data = [
            (
                row[1],
                row[3],
                str(row[4])[11:16],
                row[5]
            )
            for row in daily
        ]

        table(
            results,
            (
                "Patient",
                "Service",
                "Time",
                "Status"
            ),
            daily_data,
            height=min(6, len(daily_data))
        )

    calendar_body = section(
        right,
        "My calendar"
    )

    calendar_panel(
        calendar_body,
        rows,
        show_day
    )

    note(
        calendar_body,
        "Select a date to view your appointments. "
        "A dot indicates recorded non-cancelled visits."
    )

    show_day(
        date.today().isoformat()
    )

    body = section(
        parent,
        "Upcoming appointments"
    )

    if future:

        appointment_table(
            body,
            future[:6]
        )

    else:

        note(
            body,
            "You do not currently have any upcoming appointments."
        )

def patient_directory(parent, user, logic):

    heading(
        parent,
        "My patients",
        "View patient records associated with your appointments."
    )

    body = section(
        parent,
        "Assigned patient directory"
    )

    note(
        body,
        "Only patients associated with your assigned "
        "appointments are displayed."
    )

    search = field(
        body,
        "Search by patient name, email or phone"
    )

    result_count = tk.Label(
        body,
        text="",
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 10)
    )

    result_count.pack(
        anchor="w",
        pady=(12, 6)
    )

    results = tk.Frame(
        body,
        bg=WHITE
    )

    results.pack(
        fill="both",
        expand=True
    )

    def load(event=None):
        for widget in results.winfo_children():

            widget.destroy()

        try:
            patients = list(
                logic.list_patients(
                    user,
                    search.get().strip()
                )
            )

            result_count.config(
                text=f"{len(patients)} patient(s) found"
            )

            if not patients:

                note(
                    results,
                    "No matching patient records were found."
                )

                return

            patient_rows = [
                tuple(patient)
                for patient in patients
            ]

            for patient in patient_rows:

                if len(patient) != len(PATIENT_COLUMNS):

                    raise ValueError(
                        "Patient data mismatch: expected "
                        f"{len(PATIENT_COLUMNS)} values, "
                        f"received {len(patient)}."
                    )

            table(
                results,
                PATIENT_COLUMNS,
                patient_rows,
                height=min(10, len(patient_rows))
            )

        except (ValueError, PermissionError) as error:

            result_count.config(
                text="Unable to retrieve patient records."
            )

            note(
                results,
                str(error)
            )

    search.bind(
        "<KeyRelease>",
        load
    )

    # Search controls

    controls = tk.Frame(
        body,
        bg=WHITE
    )

    controls.pack(
        anchor="w",
        pady=(12, 0)
    )

    def clear_search():

        search.delete(0, "end")

        load()

    button(
        controls,
        "Search patients",
        load
    ).pack(
        side="left",
        padx=(0, 8)
    )

    button(
        controls,
        "Clear search",
        clear_search,
        False
    ).pack(
        side="left"
    )

    load()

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
        "Record appointment outcomes and review saved consultations."
    )

    body = section(
        parent,
        "Assigned appointments"
    )

    if not rows:

        note(
            body,
            "No assigned appointments are available."
        )

        return

    note(
        body,
        "Select a scheduled appointment to record a consultation, "
        "or select a completed appointment to review its record."
    )
    rows = sorted(
        rows,
        key=lambda row: str(row[4])
    )

    # Display appointment table

    tree = appointment_table(
        body,
        rows,
        height=min(6, len(rows))
    )

    form = section(
        parent,
        "Consultation details"
    )

    selection_label = tk.Label(
        form,
        text="No appointment selected",
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 11, "bold"),
        anchor="w",
        justify="left",
        wraplength=650
    )

    selection_label.pack(
        fill="x",
        pady=(0, 12)
    )
    tk.Label(
        form,
        text="Consultation notes",
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 10, "bold")
    ).pack(
        anchor="w",
        pady=(8, 5)
    )

    notes = tk.Text(
        form,
        height=5,
        wrap="word",
        bg="#F8FAFC",
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        highlightbackground=BORDER,
        highlightcolor="#168B85",
        highlightthickness=1,
        font=(FONT, 11)
    )

    notes.pack(
        fill="x"
    )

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
    ).pack(
        anchor="w",
        pady=12
    )

    def clear_form():

        notes.delete(
            "1.0",
            "end"
        )

        outcome.delete(
            0,
            "end"
        )

        follow_up.set(False)

    def select_appointment(event=None):

        try:

            row = selected(tree)

            clear_form()

            selection_label.config(
                text=(
                    f"Appointment #{row[0]} | "
                    f"Patient: {row[1]} | "
                    f"Status: {row[5]}"
                )
            )

        except ValueError:

            selection_label.config(
                text="No appointment selected"
            )

    tree.bind(
        "<<TreeviewSelect>>",
        select_appointment
    )
    def complete():

        row = selected(tree)

        appointment_id = int(row[0])

        status = row[5]

        consultation_notes = notes.get(
            "1.0",
            "end"
        ).strip()

        consultation_outcome = outcome.get().strip()

        if status != "Scheduled":

            raise ValueError(
                "Only scheduled appointments can be completed."
            )

        # Validate consultation information

        if not consultation_notes:

            raise ValueError(
                "Please enter the consultation notes."
            )

        if not consultation_outcome:

            raise ValueError(
                "Please enter the consultation outcome."
            )

        logic.complete(
            user,
            appointment_id,
            consultation_notes,
            consultation_outcome,
            follow_up.get()
        )
    def view():

        try:

            row = selected(tree)

            appointment_id = int(row[0])

            record = logic.view_record(
                user,
                appointment_id
            )

            if not record:

                messagebox.showinfo(
                    "Consultation record",
                    "No consultation record is available "
                    "for this appointment."
                )

                return

            follow_up_text = (
                "Yes" if record[2] else "No"
            )

            messagebox.showinfo(
                "Saved consultation record",
                f"Appointment ID: {appointment_id}"
                f"\nPatient: {row[1]}"
                f"\n\nConsultation notes:\n{record[0]}"
                f"\n\nConsultation outcome:\n{record[1]}"
                f"\n\nFollow-up required: {follow_up_text}"
            )

        except (ValueError, PermissionError) as error:

            messagebox.showwarning(
                "Unable to view record",
                str(error)
            )

    # Consultation action buttons

    controls = tk.Frame(
        form,
        bg=WHITE
    )

    controls.pack(
        anchor="w",
        pady=12
    )

    button(
        controls,
        "Complete consultation",
        lambda: run(
            complete,
            refresh
        )
    ).pack(
        side="left",
        padx=(0, 8)
    )

    button(
        controls,
        "View saved record",
        view,
        False
    ).pack(
        side="left",
        padx=(0, 8)
    )

    button(
        controls,
        "Clear form",
        clear_form,
        False
    ).pack(
        side="left"
    )
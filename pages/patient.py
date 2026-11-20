
from tkinter import messagebox

from pages.common import (
    heading, section, cards, field,
    combo, button, table, selected_id,
    action
)


def show_patient(parent, user, logic, section_name, refresh):
    if section_name == "Overview":

        heading(
            parent,
            f"Welcome, {user['name']}",
            "Your personal healthcare appointment dashboard"
        )

        data = logic.dashboard(user)

        cards(parent, [
            ("My Appointments", data["appointments"]),
            ("Booked", data["booked"]),
            ("Completed", data["completed"])
        ])

        body = section(
            parent,
            "My Recent Appointments"
        )

        appointments = logic.list_appointments(user)

        table(
            body,
            (
                "ID", "Patient", "Doctor",
                "Service", "Date and Time", "Status"
            ),
            [
                row[:6]
                for row in appointments[:8]
            ]
        )

        return

    if section_name == "My Appointments":

        heading(
            parent,
            "My Appointments",
            "View and manage your appointment history"
        )

        body = section(
            parent,
            "Appointment History"
        )

        appointments = logic.list_appointments(user)

        tree = table(
            body,
            (
                "ID", "Patient", "Doctor",
                "Service", "Date and Time", "Status"
            ),
            [
                row[:6]
                for row in appointments
            ]
        )

        def cancel_appointment():

            appointment_id = selected_id(tree)

            logic.cancel(
                user,
                appointment_id
            )

        button(
            body,
            "Cancel Selected Appointment",
            lambda: action(cancel_appointment, refresh)
        ).pack(anchor="w", pady=12)

        return

    if section_name == "Book Appointment":

        heading(
            parent,
            "Book an Appointment",
            "Choose a doctor, service and appointment time"
        )

        form = section(
            parent,
            "New Appointment"
        )

        doctor_records = logic.list_professionals(user)

        doctor, doctor_ids = combo(
            form,
            "Select Doctor",
            [
                (row[0], row[1])
                for row in doctor_records
            ]
        )

        service_records = logic.list_services(user)

        service, service_ids = combo(
            form,
            "Select Medical Service",
            [
                (row[0], row[1])
                for row in service_records
            ]
        )

        appointment_date = field(
            form,
            "Date and Time (YYYY-MM-DD HH:MM)"
        )

        def book_appointment():

            if not doctor.get() or not service.get():
                raise ValueError(
                    "Select a doctor and medical service."
                )

            logic.book(
                user,
                None,
                doctor_ids[doctor.get()],
                service_ids[service.get()],
                appointment_date.get()
            )

        button(
            form,
            "Book My Appointment",
            lambda: action(book_appointment, refresh),
            True
        ).pack(anchor="w", pady=12)

        return

    if section_name == "My Records":

        heading(
            parent,
            "My Appointment Records",
            "View completed appointment outcomes and follow-ups"
        )

        body = section(
            parent,
            "My Appointment History"
        )

        appointments = logic.list_appointments(user)

        tree = table(
            body,
            (
                "ID", "Patient", "Doctor",
                "Service", "Date and Time", "Status"
            ),
            [
                row[:6]
                for row in appointments
            ]
        )

        def view_record():

            try:
                appointment_id = selected_id(tree)

                record = logic.view_record(
                    user,
                    appointment_id
                )

                if record:

                    messagebox.showinfo(
                        "My Appointment Record",
                        f"Outcome: {record[0]}\n\n"
                        f"Follow-up: {record[1]}"
                    )

                else:

                    messagebox.showinfo(
                        "My Appointment Record",
                        "No completed appointment record available."
                    )

            except (ValueError, PermissionError) as error:

                messagebox.showwarning(
                    "Record Unavailable",
                    str(error)
                )

        button(
            body,
            "View Selected Record",
            view_record
        ).pack(anchor="w", pady=12)

        return
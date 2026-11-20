
from tkinter import Text, messagebox

from pages.common import (
    heading, section, cards, field,
    button, table, selected_id,
    action, label
)


def show_doctor(parent, user, logic, section_name, refresh):
    appointments = logic.list_appointments(user)
    if section_name == "Overview":

        heading(
            parent,
            f"Welcome, {user['name']}",
            "Your appointments and consultation workload"
        )

        data = logic.dashboard(user)

        cards(parent, [
            ("My Appointments", data["appointments"]),
            ("Booked", data["booked"]),
            ("Completed", data["completed"])
        ])

        body = section(parent, "My Appointment Schedule")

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
            "Appointments assigned to your doctor account"
        )

        body = section(
            parent,
            "Appointment Schedule"
        )

        table(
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

        return

    if section_name == "Consultation Records":

        heading(
            parent,
            "Consultation Records",
            "Record appointment outcomes and follow-up information"
        )

        body = section(
            parent,
            "Assigned Appointments"
        )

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

        form = section(
            parent,
            "Consultation Outcome"
        )

        label(
            form,
            "Select an appointment from the table above."
        ).pack(anchor="w", pady=5)

        label(
            form,
            "Outcome / Administrative Notes"
        ).pack(anchor="w", pady=(10, 4))

        notes = Text(
            form,
            height=5,
            width=65,
            wrap="word"
        )

        notes.pack(
            anchor="w",
            fill="x"
        )

        follow_up = field(
            form,
            "Follow-up Information (Optional)"
        )

        def save_consultation():

            appointment_id = selected_id(tree)

            outcome = notes.get(
                "1.0", "end"
            ).strip()

            logic.complete(
                user,
                appointment_id,
                outcome,
                follow_up.get()
            )

        button(
            form,
            "Save and Complete Appointment",
            lambda: action(save_consultation, refresh),
            True
        ).pack(anchor="w", pady=12)

        def view_record():

            try:
                appointment_id = selected_id(tree)

                record = logic.view_record(
                    user,
                    appointment_id
                )

                if record:
                    messagebox.showinfo(
                        "Appointment Record",
                        f"Outcome: {record[0]}\n\n"
                        f"Follow-up: {record[1]}"
                    )
                else:
                    messagebox.showinfo(
                        "Appointment Record",
                        "No completed record available."
                    )

            except (ValueError, PermissionError) as error:
                messagebox.showwarning(
                    "Record Unavailable",
                    str(error)
                )

        button(
            form,
            "View Selected Record",
            view_record
        ).pack(anchor="w")

        return
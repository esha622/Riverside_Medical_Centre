import tkinter as tk
from tkinter import messagebox

from pages.common import (
    title, panel, field, action, cards,
    appointment_table, chosen, execute
)


SECTIONS = (
    "Overview", "My Appointments", "Consultations"
)


def show_doctor(parent, user, logic, page, refresh):
    title(parent, page, f"Welcome, {user['name']}")

    appointments = logic.visible_appointments(user)

    if page == "Overview":
        stats = logic.dashboard(user)

        cards(parent, [
            ("My Appointments", stats["appointments"]),
            ("Scheduled", stats["scheduled"]),
            ("Completed", stats["completed"])
        ])

        body = panel(parent, "My Recent Appointments")
        appointment_table(body, appointments[:8])

    elif page == "My Appointments":
        body = panel(parent, "My Appointment Schedule")
        appointment_table(body, appointments)

    elif page == "Consultations":
        body = panel(parent, "Select Appointment")
        tree = appointment_table(body, appointments)

        form = panel(parent, "Consultation Details")

        tk.Label(
            form, text="Consultation notes",
            bg="white"
        ).pack(anchor="w")

        notes = tk.Text(form, height=5, wrap="word")
        notes.pack(fill="x", pady=(5, 12))

        outcome = field(form, "Outcome")

        follow_up = tk.BooleanVar(value=False)
        tk.Checkbutton(
            form, text="Follow-up required",
            variable=follow_up, bg="white"
        ).pack(anchor="w", pady=10)

        def save():
            logic.complete(
                user,
                int(chosen(tree)[0]),
                notes.get("1.0", "end").strip(),
                outcome.get(),
                follow_up.get()
            )

        action(
            form, "Complete Consultation",
            lambda: execute(save, refresh)
        ).pack(anchor="w", pady=7)

        def view():
            try:
                record = logic.view_record(
                    user, int(chosen(tree)[0])
                )

                if record:
                    message = (
                        f"Notes: {record[0]}\n\n"
                        f"Outcome: {record[1]}\n\n"
                        f"Follow-up: {record[2]}"
                    )
                else:
                    message = "No consultation record exists."

                messagebox.showinfo(
                    "Consultation Record", message
                )
            except (ValueError, PermissionError) as error:
                messagebox.showwarning(
                    "Unable to view", str(error)
                )

        action(
            form, "View Selected Record",
            view, False
        ).pack(anchor="w", pady=7)
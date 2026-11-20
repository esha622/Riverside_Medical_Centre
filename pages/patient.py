from tkinter import messagebox

from pages.common import (
    title, panel, cards, appointment_table,
    booking_page, action, chosen, execute
)


SECTIONS = (
    "Overview", "My Appointments",
    "Book Appointment", "My Records"
)


def show_patient(parent, user, logic, page, refresh):
    title(parent, page, f"Welcome, {user['name']}")

    appointments = logic.visible_appointments(user)

    if page == "Overview":
        stats = logic.dashboard(user)

        cards(parent, [
            ("Appointments", stats["appointments"]),
            ("Scheduled", stats["scheduled"]),
            ("Completed", stats["completed"])
        ])

        body = panel(parent, "My Recent Appointments")
        appointment_table(body, appointments[:8])

    elif page == "My Appointments":
        body = panel(parent, "My Appointment History")
        tree = appointment_table(body, appointments)

        action(
            body, "Cancel Selected Appointment",
            lambda: execute(
                lambda: logic.cancel(
                    user, int(chosen(tree)[0])
                ), refresh
            ), False
        ).pack(anchor="w", pady=12)

    elif page == "Book Appointment":
        booking_page(
            parent, user, logic, refresh,
            choose_patient=False
        )

    elif page == "My Records":
        body = panel(parent, "My Consultation History")
        tree = appointment_table(body, appointments)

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
                    message = "No completed record available."

                messagebox.showinfo(
                    "My Consultation Record", message
                )
            except (ValueError, PermissionError) as error:
                messagebox.showwarning(
                    "Unable to view", str(error)
                )

        action(
            body, "View Selected Record", view
        ).pack(anchor="w", pady=12)
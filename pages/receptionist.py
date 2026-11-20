from pages.common import (
    title, panel, cards, appointment_table,
    patient_page, booking_page, action,
    chosen, execute
)


SECTIONS = (
    "Overview", "Patients",
    "Book Appointment", "Manage Appointments"
)


def show_receptionist(parent, user, logic, page, refresh):
    title(
        parent, page,
        "Reception Desk · Riverside Medical Centre"
    )

    if page == "Overview":
        stats = logic.dashboard(user)

        cards(parent, [
            ("Appointments", stats["appointments"]),
            ("Scheduled", stats["scheduled"]),
            ("Completed", stats["completed"])
        ])

        body = panel(parent, "Recent Appointments")
        appointment_table(
            body, logic.visible_appointments(user)[:8]
        )

    elif page == "Patients":
        patient_page(parent, user, logic, refresh)

    elif page == "Book Appointment":
        booking_page(
            parent, user, logic, refresh,
            choose_patient=True
        )

    elif page == "Manage Appointments":
        body = panel(parent, "Appointment Management")

        tree = appointment_table(
            body, logic.visible_appointments(user)
        )

        action(
            body, "Cancel Selected Appointment",
            lambda: execute(
                lambda: logic.cancel(
                    user, int(chosen(tree)[0])
                ), refresh
            ), False
        ).pack(anchor="w", pady=12)
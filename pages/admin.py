import tkinter as tk

from pages.common import (
    title, panel, field, dropdown, action,
    grid_table, appointment_table, chosen,
    execute, cards, patient_page
)


SECTIONS = (
    "Overview", "Patients", "Staff", "Services",
    "Appointments", "Reports", "Accounts"
)


def show_admin(parent, user, logic, page, refresh):
    title(parent, page, "Administrator · Riverside Medical Centre")

    if page == "Overview":
        stats = logic.dashboard(user)

        cards(parent, [
            ("Patients", stats["patients"]),
            ("Staff", stats["staff"]),
            ("Appointments", stats["appointments"]),
            ("Services", stats["services"])
        ])

        body = panel(parent, "Recent Appointments")
        appointment_table(
            body, logic.visible_appointments(user)[:8]
        )

    elif page == "Patients":
        patient_page(
            parent, user, logic, refresh, can_delete=True
        )

    elif page == "Staff":
        body = panel(parent, "Healthcare Professionals")
        tree = grid_table(
            body, ("ID", "Name", "Role", "Specialism"),
            logic.staff(user)
        )

        form = panel(parent, "Add or Update Staff")
        name = field(form, "Full name")

        role_box, role_map = dropdown(
            form, "Role",
            [(r, r) for r in (
                "Doctor", "Nurse", "Receptionist"
            )]
        )
        specialism = field(form, "Specialism")
        selected_id = {"value": None}

        def select_staff(event):
            try:
                row = chosen(tree)
                selected_id["value"] = int(row[0])
                name.delete(0, "end")
                name.insert(0, row[1])
                specialism.delete(0, "end")
                specialism.insert(0, row[3])

                for display, value in role_map.items():
                    if value == row[2]:
                        role_box.set(display)
                        break
            except ValueError:
                pass

        tree.bind("<<TreeviewSelect>>", select_staff)

        buttons = tk.Frame(form, bg="white")
        buttons.pack(anchor="w", pady=12)

        action(
            buttons, "Add Staff",
            lambda: execute(
                lambda: logic.create_staff(
                    user, name.get(),
                    role_map[role_box.get()],
                    specialism.get()
                ), refresh
            )
        ).pack(side="left", padx=(0, 8))

        def update_staff():
            if selected_id["value"] is None:
                raise ValueError("Select a staff member.")

            logic.update_staff(
                user, selected_id["value"],
                name.get(), role_map[role_box.get()],
                specialism.get()
            )

        action(
            buttons, "Update Staff",
            lambda: execute(update_staff, refresh), False
        ).pack(side="left")

    elif page == "Services":
        body = panel(parent, "Medical Services")
        tree = grid_table(
            body, ("ID", "Service", "Fee (£)"),
            logic.services(user)
        )

        form = panel(parent, "Add or Update Service")
        name = field(form, "Service name")
        fee = field(form, "Fee (£)")

        def fill(event):
            try:
                row = chosen(tree)
                name.delete(0, "end")
                name.insert(0, row[1])
                fee.delete(0, "end")
                fee.insert(0, row[2])
            except ValueError:
                pass

        tree.bind("<<TreeviewSelect>>", fill)

        buttons = tk.Frame(form, bg="white")
        buttons.pack(anchor="w", pady=12)

        action(
            buttons, "Add Service",
            lambda: execute(
                lambda: logic.save_service(
                    user, name.get(), fee.get()
                ), refresh
            )
        ).pack(side="left", padx=(0, 8))

        action(
            buttons, "Update Selected",
            lambda: execute(
                lambda: logic.save_service(
                    user, name.get(), fee.get(),
                    int(chosen(tree)[0])
                ), refresh
            ), False
        ).pack(side="left")

    elif page == "Appointments":
        body = panel(parent, "All Appointments")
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
        ).pack(anchor="w", pady=10)

    elif page == "Reports":
        stats = logic.dashboard(user)

        cards(parent, [
            ("Patients", stats["patients"]),
            ("Staff", stats["staff"]),
            ("Appointments", stats["appointments"])
        ])

        body = panel(parent, "Appointments by Status")
        grid_table(
            body, ("Status", "Count"),
            stats["status"], height=5
        )

        body = panel(parent, "Most Booked Services")
        grid_table(
            body, ("Service", "Bookings"),
            stats["popular"], height=6
        )

        body = panel(parent, "Services with More Than One Booking")
        grid_table(
            body, ("Service", "Bookings"),
            stats["repeated"], height=5
        )

        body = panel(parent, "Service Fee Statistics")
        grid_table(
            body, ("MIN", "MAX", "AVG", "SUM"),
            [tuple(
                round(value, 2) if value is not None else 0
                for value in stats["fees"]
            )],
            height=2
        )

        body = panel(parent, "SQLite Query Plan")
        plan_rows = [
            (str(row[3]),)
            for row in logic.performance_plan(user)
        ]
        grid_table(
            body, ("Query plan detail",),
            plan_rows, height=4
        )

    elif page == "Accounts":
        body = panel(parent, "User Accounts")
        grid_table(
            body,
            ("ID", "Username", "Name",
             "Role", "Patient ID", "Staff ID"),
            logic.accounts(user)
        )

        form = panel(parent, "Create User Account")
        username = field(form, "Username")
        password = field(form, "Password")
        name = field(form, "Display name")

        role_box, role_map = dropdown(
            form, "Account role",
            [(r, r) for r in (
                "Administrator", "Doctor",
                "Receptionist", "Patient"
            )]
        )

        linked = field(
            form, "Patient ID or Doctor Staff ID (if applicable)"
        )

        action(
            form, "Create Account",
            lambda: execute(
                lambda: logic.create_account(
                    user, username.get(), password.get(),
                    name.get(), role_map[role_box.get()],
                    linked.get().strip()
                ), refresh
            )
        ).pack(anchor="w", pady=14)
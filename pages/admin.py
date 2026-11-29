import tkinter as tk
from tkinter import messagebox
from collections import Counter

from pages.design import (
    WHITE, PRIMARY, TEXT, FONT,
    metric_cards, status_chart, bar_chart
)

from pages.common import (
    heading, welcome, section,
    note, button, table, selected,
    split, shortcuts, run,
    get_patients, get_staff,
    get_services, get_accounts,
    get_appointments,
    patient_directory,
    appointment_browser,
    appointment_table,
    booking_page,
    cancel_appointment,
    schedule_panel,
    form_dialog,
    upcoming
)


SECTIONS = (
    "Overview",
    "Patients",
    "Staff",
    "Services",
    "Appointments",
    "Reports",
    "Accounts"
)


def show_admin(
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
            "Patient management",
            "Register, search and maintain patient records."
        )

        patient_directory(
            parent,
            user,
            logic,
            refresh,
            editable=True,
            deletable=True
        )

    elif section_name == "Staff":

        staff_page(
            parent, user, logic, refresh
        )

    elif section_name == "Services":

        services_page(
            parent, user, logic, refresh
        )

    elif section_name == "Appointments":

        appointments_page(
            parent, user, logic, refresh
        )

    elif section_name == "Reports":

        reports_page(parent, user, logic)

    elif section_name == "Accounts":

        accounts_page(
            parent, user, logic, refresh
        )

def overview(parent, user, logic):

    stats = logic.dashboard(user)
    rows = get_appointments(logic, user)

    welcome(
        parent,
        user["name"],
        "Monitor clinic activity and manage "
        "your medical centre operations."
    )

    metric_cards(
        parent,
        [
            (
                "Total patients",
                stats["patients"],
                "Registered patient records",
                "patients"
            ),
            (
                "Healthcare staff",
                stats["staff"],
                "Registered staff members",
                "staff"
            ),
            (
                "Appointments",
                stats["appointments"],
                "All recorded appointments",
                "calendar"
            ),
            (
                "Medical services",
                stats["services"],
                "Available clinic services",
                "medical"
            )
        ]
    )

    shortcuts(
        parent,
        [
            ("Manage patients", "Patients"),
            ("Manage appointments", "Appointments"),
            ("View reports", "Reports")
        ]
    )

    left, right = split(parent)

    activity = section(
        left,
        "Appointment activity"
    )

    status_chart(activity, rows)

    demand = section(
        right,
        "Most booked services"
    )

    bar_chart(demand, stats["popular"][:5])

    schedule_panel(parent, rows)

    recent = section(
        parent,
        "Upcoming appointments"
    )

    appointment_table(
        recent,
        upcoming(rows)[:8],
        height=6
    )

def staff_page(parent, user, logic, refresh):

    heading(
        parent,
        "Healthcare professionals",
        "Manage staff members, roles and specialisms."
    )

    rows = get_staff(logic, user)

    doctors = sum(
        row[2] == "Doctor"
        for row in rows
    )

    nurses = sum(
        row[2] == "Nurse"
        for row in rows
    )

    metric_cards(
        parent,
        [
            (
                "Total staff",
                len(rows),
                "All staff records",
                "staff"
            ),
            (
                "Doctors",
                doctors,
                "Medical professionals",
                "medical"
            ),
            (
                "Nurses",
                nurses,
                "Nursing professionals",
                "patients"
            )
        ]
    )

    body = section(parent, "Staff directory")

    tree = table(
        body,
        (
            "ID",
            "Full name",
            "Role",
            "Specialism"
        ),
        rows,
        height=10
    )

    roles = [
        "Doctor",
        "Nurse",
        "Receptionist"
    ]

    def add():

        form_dialog(
            parent,
            "Add staff member",
            [
                ("Full name", "", None),
                ("Role", "", roles),
                ("Specialism", "", None)
            ],
            lambda name, role, specialism:
                logic.create_staff(
                    user,
                    name,
                    role,
                    specialism
                ),
            refresh
        )

    def edit():

        try:

            row = selected(tree)

            form_dialog(
                parent,
                "Update staff member",
                [
                    ("Full name", row[1], None),
                    ("Role", row[2], roles),
                    ("Specialism", row[3], None)
                ],
                lambda name, role, specialism:
                    logic.update_staff(
                        user,
                        int(row[0]),
                        name,
                        role,
                        specialism
                    ),
                refresh
            )

        except ValueError as error:

            messagebox.showwarning(
                "Select staff member",
                str(error)
            )

    controls = tk.Frame(body, bg=WHITE)
    controls.pack(anchor="w", pady=12)

    button(
        controls,
        "+ Add staff member",
        add
    ).pack(side="left", padx=(0, 8))

    button(
        controls,
        "Edit staff member",
        edit,
        False
    ).pack(side="left")

def services_page(parent, user, logic, refresh):

    heading(
        parent,
        "Medical services",
        "Maintain available services and consultation fees."
    )

    rows = get_services(logic, user)

    body = section(
        parent,
        "Service directory"
    )

    display_rows = [
        (
            row[0],
            row[1],
            f"£{float(row[2]):.2f}"
        )
        for row in rows
    ]

    tree = table(
        body,
        ("ID", "Service name", "Fee"),
        display_rows,
        height=8
    )

    def add():

        form_dialog(
            parent,
            "Add medical service",
            [
                ("Service name", "", None),
                ("Service fee (£)", "", None)
            ],
            lambda name, fee:
                logic.save_service(
                    user, name, fee
                ),
            refresh
        )

    def edit():

        try:

            row = selected(tree)

            form_dialog(
                parent,
                "Update medical service",
                [
                    ("Service name", row[1], None),
                    ("Service fee (£)", row[2].replace("£", ""), None)
                ],
                lambda name, fee:
                    logic.save_service(
                        user,
                        name,
                        fee,
                        int(row[0])
                    ),
                refresh
            )

        except ValueError as error:

            messagebox.showwarning(
                "Select service",
                str(error)
            )

    controls = tk.Frame(body, bg=WHITE)
    controls.pack(anchor="w", pady=12)

    button(
        controls,
        "+ Add service",
        add
    ).pack(side="left", padx=(0, 8))

    button(
        controls,
        "Edit service",
        edit,
        False
    ).pack(side="left")

    prices = section(
        parent,
        "Service fee comparison (£)"
    )

    bar_chart(
        prices,
        [
            (row[1], float(row[2]))
            for row in rows
        ]
    )

def appointments_page(
    parent,
    user,
    logic,
    refresh
):

    heading(
        parent,
        "Appointment management",
        "Manage clinic bookings and appointment history."
    )

    rows = get_appointments(logic, user)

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

    booking_page(
        parent,
        user,
        logic,
        refresh
    )

def reports_page(parent, user, logic):
    heading(parent, "Reports and analytics", "Live SQL aggregate results from the clinic database.")
    report = logic.reports(user)
    total = report["appointments"]
    rate = report["completed"] / total * 100 if total else 0
    metric_cards(parent, [
        ("Registered patients", report["patients"], "SQL COUNT", "patients"),
        ("Healthcare staff", report["staff"], "SQL COUNT", "staff"),
        ("Total appointments", total, "All statuses", "calendar"),
        ("Completion rate", f"{rate:.1f}%", "Completed / all appointments", "check")])
    counts = dict(report["status"])
    body = section(parent, "Appointment status summary — GROUP BY")
    table(body, ("Status", "Total", "Percentage"), [(status, counts.get(status, 0), f"{counts.get(status, 0) / total * 100 if total else 0:.1f}%") for status in ("Scheduled", "Completed", "Cancelled")], height=3)
    for title, key in [("Service demand — JOIN and GROUP BY", "popular"), ("Appointments by doctor — JOIN and GROUP BY", "by_doctor"), ("Services with more than one booking — HAVING", "repeated")]:
        body = section(parent, title)
        bar_chart(body, report[key])
        table(body, ("Category", "Bookings"), report[key], height=5)
    body = section(parent, "Service catalogue fees — MIN, MAX, AVG, SUM")
    table(body, ("Metric", "Value"), [(label, "N/A" if value is None else f"£{value:.2f}") for label, value in zip(("Minimum", "Maximum", "Average", "Sum of listed fees (not revenue)"), report["fees"])], height=4)
    body = section(parent, "SQLite query execution plan")
    table(body, ("ID", "Parent", "Auxiliary", "Detail"), logic.performance_plan(user), height=3)

def accounts_page(
    parent,
    user,
    logic,
    refresh
):

    heading(
        parent,
        "User accounts",
        "Manage authorised access to the application."
    )

    rows = get_accounts(logic, user)

    body = section(
        parent,
        "Registered user accounts"
    )

    table(
        body,
        (
            "ID",
            "Username",
            "Display name",
            "Role",
            "Patient ID",
            "Staff ID"
        ),
        rows,
        height=10
    )

    note(
        body,
        "Passwords are not displayed. "
        "Doctor and patient accounts must be "
        "linked to the appropriate database record."
    )

    def add():

        form_dialog(
            parent,
            "Create user account",
            [
                ("Username", "", None),
                ("Password", "", None),
                ("Display name", "", None),
                (
                    "Role",
                    "",
                    [
                        "Administrator",
                        "Doctor",
                        "Receptionist",
                        "Patient"
                    ]
                ),
                ("Linked patient or staff ID", "", None)
            ],
            lambda username, password, name, role, linked_id:
                logic.create_account(
                    user,
                    username,
                    password,
                    name,
                    role,
                    linked_id
                ),
            refresh
        )

    button(
        body,
        "+ Create account",
        add
    ).pack(anchor="w", pady=12)
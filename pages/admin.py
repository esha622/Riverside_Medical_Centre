import tkinter as tk
from tkinter import ttk
from collections import Counter

from pages.common import (
    heading, section, field,
    choice, simple_choice,
    button, table, selected,
    run, welcome, shortcuts,
    split, note, upcoming,
    today_rows, appointment_table,
    appointment_browser,
    patient_management
)

from pages.design import (
    WHITE, NAVY, MUTED, TEAL,
    BLUE, FONT,
    metric_cards, bar_chart,
    status_chart, monthly_chart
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

        patient_management(
            parent,
            user,
            logic,
            refresh,
            allow_delete=True
        )

    elif section_name == "Staff":

        staff_page(
            parent,
            user,
            logic,
            refresh
        )

    elif section_name == "Services":

        services_page(
            parent,
            user,
            logic,
            refresh
        )

    elif section_name == "Appointments":

        heading(
            parent,
            "Appointment management",
            "Monitor appointments across the medical centre."
        )

        appointment_browser(
            parent,
            logic.list_appointments(user),
            lambda identifier: run(
                lambda: logic.cancel(user, identifier),
                refresh
            )
        )

    elif section_name == "Reports":

        reports_page(parent, user, logic)

    elif section_name == "Accounts":

        accounts_page(
            parent,
            user,
            logic,
            refresh
        )


def overview(parent, user, logic):

    stats = logic.dashboard(user)

    appointments = logic.list_appointments(user)

    welcome(
        parent,
        user["name"],
        "Monitor today's clinic activity and manage "
        "Riverside Medical Centre."
    )

    metric_cards(
        parent,
        [
            (
                "Registered patients",
                stats["patients"],
                "All patient records",
                "patients"
            ),
            (
                "Doctors",
                stats["doctors"],
                "Registered doctors",
                "staff"
            ),
            (
                "Today's appointments",
                len(today_rows(appointments)),
                "Appointments dated today",
                "calendar"
            ),
            (
                "Medical services",
                stats["services"],
                "Services in the catalogue",
                "services"
            )
        ]
    )

    shortcuts(
        parent,
        [
            ("Manage patients", "Patients"),
            ("View reports", "Reports"),
            ("Create account", "Accounts")
        ]
    )

    left, right = split(parent)

    activity = section(
        left,
        "Appointment activity"
    )

    note(
        activity,
        "Appointment counts over the last six calendar months."
    )

    monthly_chart(
        activity,
        appointments
    )

    distribution = section(
        right,
        "Appointment status"
    )

    status_chart(
        distribution,
        stats["status"]
    )

    left, right = split(parent)

    demand = section(
        left,
        "Most booked services"
    )

    bar_chart(
        demand,
        stats["popular"]
    )

    upcoming_body = section(
        right,
        "Upcoming workload"
    )

    future = upcoming(appointments)

    note(
        upcoming_body,
        f"{len(future)} upcoming scheduled appointments."
    )

    workload = Counter(
        row[2] for row in future
    )

    bar_chart(
        upcoming_body,
        workload.most_common(),
        BLUE
    )

    body = section(
        parent,
        "Upcoming appointments"
    )

    appointment_table(
        body,
        future[:6]
    )


def reports_page(parent, user, logic):

    heading(
        parent,
        "Reports and analytics",
        "Understand service demand, appointment activity "
        "and clinic performance."
    )

    stats = logic.dashboard(user)
    appointments = logic.list_appointments(user)
    staff = logic.list_staff(user)

    statuses = {
        str(status): int(count)
        for status, count in stats["status"]
    }

    total = stats["appointments"]
    completed = statuses.get("Completed", 0)
    cancelled = statuses.get("Cancelled", 0)
    scheduled = statuses.get("Scheduled", 0)

    completion_rate = (
        completed / total * 100
        if total else 0
    )

    cancellation_rate = (
        cancelled / total * 100
        if total else 0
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
                "Total staff",
                len(staff),
                "All healthcare staff records",
                "staff"
            ),
            (
                "Total appointments",
                total,
                "All recorded appointments",
                "calendar"
            ),
            (
                "Completed share",
                f"{completion_rate:.1f}%",
                "Completed / all appointments",
                "check"
            )
        ]
    )

    left, right = split(parent)

    activity = section(
        left,
        "Monthly appointment activity"
    )

    monthly_chart(
        activity,
        appointments
    )

    status_body = section(
        right,
        "Appointment distribution"
    )

    status_chart(
        status_body,
        stats["status"]
    )

    left, right = split(parent)

    demand = section(
        left,
        "Service demand"
    )

    popular = [
        tuple(row)
        for row in stats["popular"]
    ]

    bar_chart(demand, popular)

    frequent = section(
        right,
        "Frequently booked services"
    )

    frequent_rows = [
        (name, count)
        for name, count in popular
        if count > 1
    ]

    table(
        frequent,
        ("Service", "Bookings"),
        frequent_rows,
        height=5
    )

    note(
        frequent,
        "Services with more than one recorded booking."
    )

    fees = stats["fees"]

    def money(value):

        if value is None:
            return "N/A"

        return f"£{float(value):,.2f}"

    heading(
        parent,
        "Service pricing"
    )

    metric_cards(
        parent,
        [
            (
                "Minimum fee",
                money(fees[0]),
                "Lowest listed service price",
                "services"
            ),
            (
                "Maximum fee",
                money(fees[1]),
                "Highest listed service price",
                "services"
            ),
            (
                "Average fee",
                money(fees[2]),
                "Mean listed service price",
                "reports"
            ),
            (
                "Sum of fees",
                money(fees[3]),
                "Sum of catalogue prices",
                "reports"
            )
        ]
    )

    insights = section(
        parent,
        "Management insights"
    )

    if total:

        note(
            insights,
            f"{scheduled} of {total} appointments "
            "are marked Scheduled."
        )

        note(
            insights,
            f"{completed} appointments are completed "
            f"({completion_rate:.1f}% of all records)."
        )

        note(
            insights,
            f"{cancelled} appointments are cancelled "
            f"({cancellation_rate:.1f}% of all records)."
        )

    else:

        note(
            insights,
            "No appointments have been recorded."
        )

    if popular:

        top_service, bookings = max(
            popular,
            key=lambda row: row[1]
        )

        note(
            insights,
            f"The most booked service is {top_service}, "
            f"with {bookings} recorded bookings."
        )

    overdue = [
        row for row in appointments
        if row[5] == "Scheduled"
        and row not in upcoming(appointments)
    ]

    if overdue:

        note(
            insights,
            f"{len(overdue)} scheduled appointments "
            "have passed their recorded appointment time. "
            "Review their status."
        )

    note(
        insights,
        "Service prices are catalogue values. "
        "They do not represent collected revenue."
    )

    workload = section(
        parent,
        "Appointments by doctor"
    )

    doctor_counts = Counter(
        row[2] for row in appointments
    )

    bar_chart(
        workload,
        doctor_counts.most_common(),
        BLUE
    )


def staff_page(parent, user, logic, refresh):

    heading(
        parent,
        "Staff management",
        "Manage healthcare professionals and specialisms."
    )

    staff = logic.list_staff(user)

    metric_cards(
        parent,
        [
            (
                "Total staff",
                len(staff),
                "Registered staff members",
                "staff"
            ),
            (
                "Doctors",
                sum(row[2] == "Doctor" for row in staff),
                "Medical professionals",
                "patients"
            ),
            (
                "Nurses",
                sum(row[2] == "Nurse" for row in staff),
                "Nursing staff",
                "services"
            )
        ]
    )

    body = section(
        parent,
        "Staff directory"
    )

    table(
        body,
        ("ID", "Name", "Role", "Specialism"),
        staff
    )

    form = section(
        parent,
        "Add healthcare professional"
    )

    name = field(form, "Full name")

    role = simple_choice(
        form,
        "Professional role",
        ("Doctor", "Nurse", "Receptionist")
    )

    specialism = field(
        form,
        "Medical specialism"
    )

    def save():

        if not role.get():
            raise ValueError("Select a staff role.")

        logic.add_staff(
            user,
            name.get(),
            role.get(),
            specialism.get()
        )

    button(
        form,
        "Add staff member",
        lambda: run(save, refresh)
    ).pack(anchor="w", pady=15)


def services_page(parent, user, logic, refresh):

    heading(
        parent,
        "Medical services",
        "Maintain the service catalogue and consultation fees."
    )

    services = logic.list_services(user)

    left, right = split(parent)

    body = section(
        left,
        "Available services"
    )

    tree = table(
        body,
        ("ID", "Service", "Fee (£)"),
        [
            (
                row[0],
                row[1],
                f"{float(row[2]):.2f}"
            )
            for row in services
        ]
    )

    form = section(
        right,
        "Add or update service"
    )

    name = field(form, "Service name")
    fee = field(form, "Service fee (£)")

    def fill(event):

        try:

            row = selected(tree)

            name.delete(0, "end")
            name.insert(0, row[1])

            fee.delete(0, "end")
            fee.insert(0, row[2])

        except ValueError:
            pass

    tree.bind(
        "<<TreeviewSelect>>",
        fill
    )

    button(
        form,
        "Add service",
        lambda: run(
            lambda: logic.add_service(
                user,
                name.get(),
                fee.get()
            ),
            refresh
        )
    ).pack(fill="x", pady=(15, 6))

    def update():

        service_id = int(
            selected(tree)[0]
        )

        logic.update_service(
            user,
            service_id,
            name.get(),
            fee.get()
        )

    button(
        form,
        "Update selected",
        lambda: run(update, refresh),
        False
    ).pack(fill="x", pady=6)


def accounts_page(parent, user, logic, refresh):

    heading(
        parent,
        "User accounts",
        "Manage authorised access to Riverside Medical Centre."
    )

    accounts = logic.list_users(user)

    metric_cards(
        parent,
        [
            (
                "Total accounts",
                len(accounts),
                "Registered system accounts",
                "accounts"
            ),
            (
                "Doctor accounts",
                sum(
                    row[3] == "Doctor"
                    for row in accounts
                ),
                "Clinical access",
                "staff"
            ),
            (
                "Patient accounts",
                sum(
                    row[3] == "Patient"
                    for row in accounts
                ),
                "Patient portal access",
                "patients"
            )
        ]
    )

    body = section(
        parent,
        "Account directory"
    )

    table(
        body,
        (
            "ID",
            "Username",
            "Display Name",
            "Role",
            "Patient ID",
            "Staff ID"
        ),
        accounts,
        height=6
    )

    left, right = split(parent)

    form = section(
        left,
        "Create user account"
    )

    username = field(form, "Username")

    password = field(
        form,
        "Password",
        secret=True
    )

    show_password = tk.BooleanVar(value=False)

    ttk.Checkbutton(
        form,
        text="Show password",
        variable=show_password,
        command=lambda: password.configure(
            show="" if show_password.get() else "•"
        )
    ).pack(anchor="w", pady=5)

    name = field(form, "Display name")

    role = simple_choice(
        form,
        "Account role",
        (
            "Administrator",
            "Doctor",
            "Receptionist",
            "Patient"
        )
    )

    linked = simple_choice(
        form,
        "Linked patient or doctor",
        ()
    )

    linked.configure(state="disabled")

    links = {}

    help_body = section(
        right,
        "Account permissions"
    )

    permissions = tk.Label(
        help_body,
        text="Select an account role.",
        bg=WHITE,
        fg=NAVY,
        wraplength=260,
        justify="left",
        font=(FONT, 11)
    )

    permissions.pack(anchor="w", pady=8)

    role_descriptions = {
        "Administrator":
            "Manage patients, staff, services, "
            "appointments, reports and accounts.",

        "Doctor":
            "Access assigned patients and appointments. "
            "Record consultation outcomes.",

        "Receptionist":
            "Register patients and manage appointments.",

        "Patient":
            "Access personal appointments and "
            "permitted consultation records."
    }

    def update_role(event=None):

        links.clear()

        linked.set("")
        linked.configure(values=())

        chosen_role = role.get()

        permissions.configure(
            text=role_descriptions.get(
                chosen_role,
                ""
            )
        )

        if chosen_role == "Doctor":

            records = logic.list_professionals(user)

            used_ids = {
                str(row[5])
                for row in accounts
                if row[5] != ""
            }

        elif chosen_role == "Patient":

            records = logic.list_patients(user)

            used_ids = {
                str(row[4])
                for row in accounts
                if row[4] != ""
            }

        else:

            linked.configure(
                state="disabled"
            )

            return

        for record in records:

            identifier = record[0]

            if str(identifier) in used_ids:
                continue

            links[
                f"{record[1]} (ID {identifier})"
            ] = identifier

        linked.configure(
            values=list(links),
            state="readonly"
        )

        if not links:

            permissions.configure(
                text=(
                    role_descriptions[chosen_role]
                    + "\n\nNo unlinked records available. "
                    "Create the patient or doctor first."
                )
            )

    role.bind(
        "<<ComboboxSelected>>",
        update_role
    )

    note(
        help_body,
        "Passwords must contain at least eight characters."
    )

    note(
        help_body,
        "Doctor and patient accounts must be linked "
        "to an existing database record."
    )

    def create():

        if not role.get():
            raise ValueError("Select an account role.")

        linked_id = None

        if role.get() in ("Doctor", "Patient"):

            if linked.get() not in links:

                raise ValueError(
                    "Select an existing patient or doctor."
                )

            linked_id = links[linked.get()]

        logic.create_user(
            user,
            username.get(),
            password.get(),
            role.get(),
            name.get(),
            linked_id
        )

    button(
        form,
        "Create account",
        lambda: run(create, refresh)
    ).pack(fill="x", pady=15)
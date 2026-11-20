
from tkinter import ttk, messagebox

from pages.common import (
    heading, panel, section, cards,
    field, button, table, selected_id,
    action, bar_chart, label
)


def show_admin(parent, user, logic, section_name, refresh):
    if section_name == "Overview":

        heading(
            parent,
            "Administrator Dashboard",
            "Overview of Riverside Medical Centre"
        )

        data = logic.dashboard(user)

        cards(parent, [
            ("Patients", data["patients"]),
            ("Doctors", data["doctors"]),
            ("Appointments", data["appointments"]),
            ("Services", data["services"])
        ])

        body = section(parent, "Appointment Status")

        for status, count in data["by_status"].items():
            label(
                body,
                f"{status}: {count}"
            ).pack(anchor="w", pady=4)

        body = section(parent, "Most Requested Services")

        bar_chart(
            body,
            data["popular_services"]
        )

        return
    
    if section_name == "Patients":

        heading(
            parent,
            "Patient Management",
            "Register, search, update and delete patient records"
        )

        search_body = section(parent, "Search Patients")
        search_entry = field(
            search_body,
            "Search by name or email"
        )

        results_body = section(
            parent,
            "Registered Patients"
        )

        form = section(parent, "Patient Information")

        name = field(form, "Full Name")
        email = field(form, "Email")
        phone = field(form, "Phone")
        dob = field(
            form,
            "Date of Birth (YYYY-MM-DD)"
        )

        selected_patient = {"id": None}

        def load_patients():

            for widget in results_body.winfo_children():
                widget.destroy()

            rows = logic.list_patients(
                user,
                search_entry.get()
            )

            tree = table(
                results_body,
                (
                    "ID", "Name", "Email",
                    "Phone", "Date of Birth"
                ),
                rows
            )

            def select_patient(event=None):

                selection = tree.selection()

                if not selection:
                    return

                values = tree.item(
                    selection[0], "values"
                )

                selected_patient["id"] = int(values[0])

                entries = [name, email, phone, dob]

                for entry, value in zip(
                    entries, values[1:]
                ):
                    entry.delete(0, "end")
                    entry.insert(0, value)

            tree.bind(
                "<<TreeviewSelect>>",
                select_patient
            )

        button(
            search_body,
            "Search",
            load_patients
        ).pack(anchor="w", pady=8)

        load_patients()

        def add_patient():

            logic.create_patient(
                user,
                name.get(),
                email.get(),
                phone.get(),
                dob.get()
            )

        def update_patient():

            if selected_patient["id"] is None:
                raise ValueError(
                    "Select a patient first."
                )

            logic.update_patient(
                user,
                selected_patient["id"],
                name.get(),
                email.get(),
                phone.get(),
                dob.get()
            )

        def delete_patient():

            if selected_patient["id"] is None:
                raise ValueError(
                    "Select a patient first."
                )

            confirmed = messagebox.askyesno(
                "Confirm Deletion",
                "Delete this patient record?"
            )

            if confirmed:
                logic.delete_patient(
                    user,
                    selected_patient["id"]
                )
                refresh()

        actions = panel(parent)

        button(
            actions,
            "Add Patient",
            lambda: action(add_patient, refresh),
            True
        ).pack(side="left", padx=5)

        button(
            actions,
            "Update Patient",
            lambda: action(update_patient, refresh)
        ).pack(side="left", padx=5)

        button(
            actions,
            "Delete Patient",
            lambda: action(delete_patient)
        ).pack(side="left", padx=5)

        return

    if section_name == "Staff":

        heading(
            parent,
            "Staff Management",
            "Manage system accounts and staff access"
        )

        body = section(parent, "Existing Accounts")

        table(
            body,
            ("ID", "Username", "Name", "Role"),
            logic.list_users(user)
        )

        form = section(parent, "Create New Account")

        username = field(form, "Username")
        full_name = field(form, "Full Name")
        password = field(form, "Password")

        label(
            form, "Select Role"
        ).pack(anchor="w", pady=(10, 3))

        role = ttk.Combobox(
            form,
            values=[
                "Administrator",
                "Doctor",
                "Receptionist",
                "Patient"
            ],
            state="readonly"
        )

        role.pack(anchor="w")
        role.set("Doctor")

        label(
            form,
            "Patient accounts must also be linked "
            "to the correct patient profile.",
            9
        ).pack(anchor="w", pady=8)

        def create_account():

            logic.create_user(
                user,
                username.get(),
                password.get(),
                role.get(),
                full_name.get()
            )

        button(
            form,
            "Create Account",
            lambda: action(create_account, refresh),
            True
        ).pack(anchor="w", pady=12)

        return
    
    if section_name == "Services":

        heading(
            parent,
            "Medical Services",
            "Manage services and appointment durations"
        )

        body = section(parent, "Available Services")

        tree = table(
            body,
            ("ID", "Service", "Duration (Minutes)"),
            logic.list_services(user)
        )

        form = section(parent, "Service Information")

        service_name = field(
            form,
            "Service Name"
        )

        duration = field(
            form,
            "Duration in Minutes"
        )

        def fill_service(event=None):

            selection = tree.selection()

            if not selection:
                return

            values = tree.item(
                selection[0], "values"
            )

            service_name.delete(0, "end")
            service_name.insert(0, values[1])

            duration.delete(0, "end")
            duration.insert(0, values[2])

        tree.bind(
            "<<TreeviewSelect>>",
            fill_service
        )

        def add_service():

            logic.add_service(
                user,
                service_name.get(),
                duration.get()
            )

        def update_service():

            logic.update_service(
                user,
                selected_id(tree),
                service_name.get(),
                duration.get()
            )

        actions = panel(parent)

        button(
            actions,
            "Add Service",
            lambda: action(add_service, refresh),
            True
        ).pack(side="left", padx=5)

        button(
            actions,
            "Update Service",
            lambda: action(update_service, refresh)
        ).pack(side="left", padx=5)

        return

    if section_name == "Appointments":

        heading(
            parent,
            "Appointment Management",
            "Monitor all appointments in the centre"
        )

        body = section(parent, "All Appointments")

        rows = [
            record[:6]
            for record in logic.list_appointments(user)
        ]

        tree = table(
            body,
            (
                "ID", "Patient", "Doctor",
                "Service", "Date and Time", "Status"
            ),
            rows
        )

        def cancel_appointment():

            logic.cancel(
                user,
                selected_id(tree)
            )

        button(
            body,
            "Cancel Selected Appointment",
            lambda: action(cancel_appointment, refresh)
        ).pack(anchor="w", pady=10)

        return

    # ----------------------------------------
    # 6. REPORTS
    # ----------------------------------------

    if section_name == "Reports":

        heading(
            parent,
            "Operational Reports",
            "SQL-based summaries for management decisions"
        )

        data = logic.dashboard(user)

        cards(parent, [
            ("Appointments", data["appointments"]),
            ("Patients", data["patients"]),
            ("Doctors", data["doctors"])
        ])

        body = section(
            parent,
            "Appointments by Status"
        )

        table(
            body,
            ("Status", "Total"),
            list(data["by_status"].items()),
            height=5
        )

        body = section(
            parent,
            "Services Ranked by Bookings"
        )

        table(
            body,
            ("Medical Service", "Bookings"),
            data["popular_services"],
            height=7
        )
        return
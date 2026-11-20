
from pages.common import (
    heading, section, cards, field,
    combo, button, table, selected_id,
    action, calendar_overview
)

def receptionist(parent, user, logic, section_name, refresh):

    if section_name == "Overview":
        heading(
            parent,
            "Receptionist Dashboard",
            "Front desk and appointment management"
        )

        data = logic.dashboard(user)

        cards(parent, [
            ("Appointments", data["appointments"]),
            ("Booked", data["booked"]),
            ("Completed", data["completed"])
        ])

        body = section(
            parent,
            "This Month's Appointment Calendar"
        )

        calendar_overview(
            body,
            logic.list_appointments(user)
        )

        body = section(
            parent,
            "Recent Appointments"
        )

        rows = logic.list_appointments(user)

        table(
            body,
            (
                "ID", "Patient", "Doctor",
                "Service", "Date and Time", "Status"
            ),
            [
                row[:6]
                for row in rows[:8]
            ]
        )

        return

    if section_name == "Patients":

        heading(
            parent,
            "Patient Registration",
            "Register and view fictional patient records"
        )

        body = section(
            parent,
            "Registered Patients"
        )

        table(
            body,
            (
                "ID", "Name", "Email",
                "Phone", "Date of Birth"
            ),
            logic.list_patients(user)
        )

        form = section(
            parent,
            "Register New Patient"
        )

        name = field(
            form,
            "Full Name"
        )

        email = field(
            form,
            "Email Address"
        )

        phone = field(
            form,
            "Phone Number"
        )

        dob = field(
            form,
            "Date of Birth (YYYY-MM-DD)"
        )

        def register_patient():

            logic.create_patient(
                user,
                name.get(),
                email.get(),
                phone.get(),
                dob.get()
            )

        button(
            form,
            "Register Patient",
            lambda: action(register_patient, refresh),
            True
        ).pack(anchor="w", pady=12)

        return

    if section_name == "Book Appointment":

        heading(
            parent,
            "Book Appointment",
            "Schedule a visit for a registered patient"
        )

        form = section(
            parent,
            "New Appointment"
        )
        patient_records = logic.list_patients(user)

        patient, patient_ids = combo(
            form,
            "Select Patient",
            [
                (row[0], row[1])
                for row in patient_records
            ]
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

        # Load services from SQLite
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
            "Appointment Date and Time (YYYY-MM-DD HH:MM)"
        )

        def save_appointment():

            if not all([
                patient.get(),
                doctor.get(),
                service.get()
            ]):
                raise ValueError(
                    "Select a patient, doctor and service."
                )

            logic.book(
                user,
                patient_ids[patient.get()],
                doctor_ids[doctor.get()],
                service_ids[service.get()],
                appointment_date.get()
            )

        button(
            form,
            "Confirm Appointment",
            lambda: action(save_appointment, refresh),
            True
        ).pack(anchor="w", pady=12)

        return
    
    if section_name == "Manage Appointments":

        heading(
            parent,
            "Manage Appointments",
            "View and cancel existing bookings"
        )

        body = section(
            parent,
            "Appointment Register"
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
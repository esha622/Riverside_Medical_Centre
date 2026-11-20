from datetime import datetime, timedelta
from sqlalchemy import select

from database import (
    start_database, Patient, Staff, Service, Appointment
)
from datalayer import ClinicDAL
from logic import hash_password


def main():
    session = start_database()
    dal = ClinicDAL(session)

    try:
        patients = [
            ("Maya", "Sharma", "1998-04-17",
             "07000000001", "maya@example.test"),
            ("Alex", "Taylor", "1990-09-02",
             "07000000002", "alex@example.test"),
            ("Sam", "Wilson", "2001-06-11",
             "07000000003", "sam@example.test")
        ]

        for first, last, dob, phone, email in patients:
            existing = session.scalar(
                select(Patient).where(Patient.email == email)
            )
            if existing is None:
                dal.add_patient(first, last, dob, phone, email)

        doctors = [
            ("Olivia", "Patel", "General Practice"),
            ("James", "Reed", "Cardiology")
        ]

        for first, last, specialism in doctors:
            existing = session.scalar(
                select(Staff).where(
                    Staff.first_name == first,
                    Staff.last_name == last
                )
            )
            if existing is None:
                dal.add_staff(first, last, "Doctor", specialism)

        services = [
            ("General Consultation", 45.00),
            ("Follow-up Consultation", 30.00),
            ("Cardiology Review", 80.00)
        ]

        for name, fee in services:
            existing = session.scalar(
                select(Service).where(Service.service_name == name)
            )
            if existing is None:
                dal.add_service(name, fee)

        maya = session.scalar(
            select(Patient).where(
                Patient.email == "maya@example.test"
            )
        )

        olivia = session.scalar(
            select(Staff).where(
                Staff.first_name == "Olivia",
                Staff.last_name == "Patel"
            )
        )

        consultation = session.scalar(
            select(Service).where(
                Service.service_name == "General Consultation"
            )
        )

        accounts = [
            ("admin", "Admin@12345", "Administrator",
             "System Administrator", None, None),

            ("doctor", "Doctor@12345", "Doctor",
             "Dr Olivia Patel", None, olivia.staff_id),

            ("reception", "Reception@12345", "Receptionist",
             "Reception Desk", None, None),

            ("patient", "Patient@12345", "Patient",
             "Maya Sharma", maya.patient_id, None)
        ]

        for username, password, role, name, pid, sid in accounts:
            if dal.get_user(username) is None:
                dal.add_user(
                    username,
                    hash_password(password),
                    name, role, pid, sid
                )

        existing = session.scalar(
            select(Appointment).where(
                Appointment.patient_id == maya.patient_id,
                Appointment.staff_id == olivia.staff_id
            )
        )

        if existing is None:
            future = (
                datetime.now() + timedelta(days=3)
            ).replace(
                hour=10, minute=0,
                second=0, microsecond=0
            )

            dal.add_appointment(
                maya.patient_id,
                olivia.staff_id,
                consultation.service_id,
                future.strftime("%Y-%m-%d %H:%M")
            )

        print("Fictional demonstration data created.")

    finally:
        session.close()


if __name__ == "__main__":
    main()
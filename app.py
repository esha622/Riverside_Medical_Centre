import tkinter as tk

from sqlalchemy import select

from database import (
    start_database,
    User,
    Patient,
    Staff
)

from datalayer import ClinicDAL
from logic import ClinicLogic, hash_password
from gui import RiversideGUI


def prepare_demo_accounts(session):
    """
    Add fictional demonstration users if missing.

    Existing accounts and passwords are preserved.
    Existing patient and appointment data is not deleted.
    """
    doctor = session.scalar(
        select(Staff).where(
            Staff.first_name == "Olivia",
            Staff.last_name == "Patel",
            Staff.role == "Doctor"
        )
    )

    if doctor is None:
        doctor = Staff(
            first_name="Olivia",
            last_name="Patel",
            role="Doctor",
            specialism="General Practice"
        )
        session.add(doctor)
        session.flush()

    patient = session.scalar(
        select(Patient).where(
            Patient.email == "maya@example.test"
        )
    )

    if patient is None:
        patient = Patient(
            first_name="Maya",
            last_name="Sharma",
            dob="1998-04-17",
            phone="07000000001",
            email="maya@example.test"
        )
        session.add(patient)
        session.flush()

    accounts = [
        {
            "username": "admin",
            "password": "Admin@12345",
            "display_name": "System Administrator",
            "role": "Administrator",
            "patient_id": None,
            "staff_id": None
        },
        {
            "username": "doctor",
            "password": "Doctor@12345",
            "display_name": "Dr Olivia Patel",
            "role": "Doctor",
            "patient_id": None,
            "staff_id": doctor.staff_id
        },
        {
            "username": "reception",
            "password": "Reception@12345",
            "display_name": "Reception Desk",
            "role": "Receptionist",
            "patient_id": None,
            "staff_id": None
        },
        {
            "username": "patient",
            "password": "Patient@12345",
            "display_name": "Maya Sharma",
            "role": "Patient",
            "patient_id": patient.patient_id,
            "staff_id": None
        }
    ]

    for data in accounts:
        existing = session.scalar(
            select(User).where(
                User.username == data["username"]
            )
        )

        if existing is None:
            new_user = User(
                username=data["username"],
                password_hash=hash_password(data["password"]),
                display_name=data["display_name"],
                role=data["role"],
                patient_id=data["patient_id"],
                staff_id=data["staff_id"]
            )

            session.add(new_user)

    session.commit()


def main():
    session = start_database()

    try:
        prepare_demo_accounts(session)

        dal = ClinicDAL(session)
        logic = ClinicLogic(dal)

        root = tk.Tk()
        RiversideGUI(root, logic)
        root.mainloop()

    except Exception as error:
        session.rollback()
        print("Application error:", error)
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()

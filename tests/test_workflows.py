from datetime import datetime, timedelta

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from database import Base
from datalayer import ClinicDAL
from logic import ClinicLogic
from security import hash_password, verify_password


@pytest.fixture
def clinic():
    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def foreign_keys(connection, record):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)

    Session = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )
    session = Session()

    dal = ClinicDAL(session)
    logic = ClinicLogic(dal)

    patient = dal.add_patient(
        "Maya", "Sharma", "1998-04-17",
        "07000000001", "maya@example.test"
    )

    other = dal.add_patient(
        "Alex", "Taylor", "1990-09-02",
        "07000000002", "alex@example.test"
    )

    doctor = dal.add_staff(
        "Olivia", "Patel", "Doctor", "GP"
    )

    service = dal.add_service("Consultation", 45.00)

    dal.add_user(
        "admin", hash_password("Admin@12345"),
        "Admin", "Administrator"
    )

    dal.add_user(
        "doctor", hash_password("Doctor@12345"),
        "Dr Patel", "Doctor", staff_id=doctor.staff_id
    )

    dal.add_user(
        "reception", hash_password("Reception@12345"),
        "Reception", "Receptionist"
    )

    dal.add_user(
        "patient", hash_password("Patient@12345"),
        "Maya", "Patient", patient_id=patient.patient_id
    )

    yield logic, dal, patient, other, doctor, service

    session.close()
    engine.dispose()


def future_time():
    return (
        datetime.now() + timedelta(days=5)
    ).strftime("%Y-%m-%d 10:00")


def test_password_security():
    stored = hash_password("Example@123")

    assert "Example@123" not in stored
    assert verify_password("Example@123", stored)
    assert not verify_password("WrongPassword", stored)


def test_login(clinic):
    logic, *_ = clinic

    user = logic.login("admin", "Admin@12345")
    assert user["role"] == "Administrator"

    with pytest.raises(ValueError):
        logic.login("admin", "wrong")


def test_patient_registration(clinic):
    logic, *_ = clinic
    admin = logic.login("admin", "Admin@12345")

    patient = logic.create_patient(
        admin, "New Patient", "2000-01-01",
        "07000000003", "new@example.test"
    )

    assert patient.patient_id is not None


def test_duplicate_patient(clinic):
    logic, *_ = clinic
    admin = logic.login("admin", "Admin@12345")

    with pytest.raises(ValueError):
        logic.create_patient(
            admin, "Another Patient", "2000-01-01",
            "07000000004", "maya@example.test"
        )


def test_invalid_date_of_birth(clinic):
    logic, *_ = clinic
    admin = logic.login("admin", "Admin@12345")

    with pytest.raises(ValueError):
        logic.create_patient(
            admin, "Invalid Person", "wrong-date",
            "07000000005", "invalid@example.test"
        )


def test_booking_conflict(clinic):
    logic, dal, patient, other, doctor, service = clinic
    reception = logic.login("reception", "Reception@12345")

    when = future_time()

    logic.book(
        reception, patient.patient_id,
        doctor.staff_id, service.service_id, when
    )

    with pytest.raises(ValueError):
        logic.book(
            reception, other.patient_id,
            doctor.staff_id, service.service_id, when
        )


def test_patient_access_control(clinic):
    logic, dal, patient, other, doctor, service = clinic

    reception = logic.login("reception", "Reception@12345")
    patient_user = logic.login("patient", "Patient@12345")

    booking = logic.book(
        reception, other.patient_id,
        doctor.staff_id, service.service_id,
        future_time()
    )

    assert logic.visible_appointments(patient_user) == []

    with pytest.raises(PermissionError):
        logic.cancel(patient_user, booking.appointment_id)


def test_doctor_completes_appointment(clinic):
    logic, dal, patient, other, doctor, service = clinic

    reception = logic.login("reception", "Reception@12345")
    doctor_user = logic.login("doctor", "Doctor@12345")
    patient_user = logic.login("patient", "Patient@12345")

    booking = logic.book(
        reception, patient.patient_id,
        doctor.staff_id, service.service_id,
        future_time()
    )

    logic.complete(
        doctor_user, booking.appointment_id,
        "Fictional consultation notes",
        "Follow-up advised", True
    )

    record = logic.view_record(
        patient_user, booking.appointment_id
    )

    assert record[1] == "Follow-up advised"


def test_reception_cannot_read_clinical_notes(clinic):
    logic, *_ = clinic
    reception = logic.login("reception", "Reception@12345")

    with pytest.raises(PermissionError):
        logic.view_record(reception, 1)


def test_report_aggregates(clinic):
    logic, *_ = clinic
    admin = logic.login("admin", "Admin@12345")

    report = logic.dashboard(admin)

    assert report["patients"] == 2
    assert report["staff"] == 1
    assert report["services"] == 1
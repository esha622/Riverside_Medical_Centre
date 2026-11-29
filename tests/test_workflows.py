import pytest

from datetime import datetime, timedelta

from sqlalchemy import create_engine, event, select, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from database import (
    Base,
    Patient,
    Appointment
)

from datalayer import ClinicDAL
from logic import ClinicLogic, hash_password

@pytest.fixture
def clinic():

    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)

    Session = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    session = Session()

    dal = ClinicDAL(session)
    logic = ClinicLogic(dal)
    patient1 = dal.add_patient(
        "Test", "Patient",
        "1998-05-10",
        "07000000101",
        "patient1@example.test"
    )

    patient2 = dal.add_patient(
        "Second", "Patient",
        "1995-08-12",
        "07000000102",
        "patient2@example.test"
    )

    doctor1 = dal.add_staff(
        "Test", "Doctor",
        "Doctor",
        "General Practice"
    )

    doctor2 = dal.add_staff(
        "Second", "Doctor",
        "Doctor",
        "Cardiology"
    )

    service1 = dal.add_service(
        "General Consultation", 45.00
    )

    dal.add_service(
        "Follow-up Consultation", 30.00
    )

    dal.add_service(
        "Cardiology Review", 80.00
    )

    password = "Test@12345"
    encrypted = hash_password(password)

    dal.add_user(
        "admin", encrypted,
        "Test Administrator",
        "Administrator"
    )

    dal.add_user(
        "reception", encrypted,
        "Test Receptionist",
        "Receptionist"
    )

    dal.add_user(
        "doctor", encrypted,
        "Test Doctor",
        "Doctor",
        staff_id=doctor1.staff_id
    )

    dal.add_user(
        "patient", encrypted,
        "Test Patient",
        "Patient",
        patient_id=patient1.patient_id
    )

    admin = logic.login("admin", password)

    receptionist = logic.login(
        "reception", password
    )

    doctor = logic.login("doctor", password)

    patient = logic.login("patient", password)

    yield {
        "session": session,
        "dal": dal,
        "logic": logic,
        "admin": admin,
        "receptionist": receptionist,
        "doctor": doctor,
        "patient": patient,
        "patient1": patient1.patient_id,
        "patient2": patient2.patient_id,
        "doctor1": doctor1.staff_id,
        "doctor2": doctor2.staff_id,
        "service": service1.service_id
    }

    session.close()
    engine.dispose()

def future_date(days=3):

    return (
        datetime.now() + timedelta(days=days)
    ).strftime("%Y-%m-%d %H:%M")


def create_booking(clinic, days=3):

    return clinic["logic"].book(
        clinic["receptionist"],
        clinic["patient1"],
        clinic["doctor1"],
        clinic["service"],
        future_date(days)
    )

def test_valid_login(clinic):

    user = clinic["logic"].login(
        "admin", "Test@12345"
    )

    assert user["role"] == "Administrator"


def test_invalid_password(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].login(
            "admin", "wrongpassword"
        )


def test_invalid_username(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].login(
            "unknown_user", "Test@12345"
        )


def test_password_is_hashed(clinic):

    account = clinic["dal"].get_user("admin")

    assert account.password_hash != "Test@12345"

def test_create_patient(clinic):

    patient = clinic["logic"].create_patient(
        clinic["receptionist"],
        "New Patient",
        "2000-01-15",
        "07000000103",
        "new@example.test"
    )

    assert patient.patient_id is not None

    assert patient.first_name == "New"


def test_read_patient(clinic):

    patients = clinic["logic"].patients(
        clinic["admin"]
    )

    assert len(patients) == 2


def test_search_patient(clinic):

    patients = clinic["logic"].patients(
        clinic["admin"],
        "Second"
    )

    assert len(patients) == 1

    assert patients[0][1] == "Second Patient"


def test_update_patient(clinic):

    clinic["logic"].update_patient(
        clinic["receptionist"],
        clinic["patient1"],
        "Updated Patient",
        "1998-05-10",
        "07000000101",
        "updated@example.test"
    )

    patient = clinic["dal"].patient(
        clinic["patient1"]
    )

    assert patient.first_name == "Updated"

    assert patient.email == "updated@example.test"


def test_delete_patient(clinic):

    clinic["logic"].delete_patient(
        clinic["admin"],
        clinic["patient2"]
    )

    patient = clinic["dal"].patient(
        clinic["patient2"]
    )

    assert patient is None

def test_invalid_email(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].create_patient(
            clinic["receptionist"],
            "Invalid Patient",
            "2000-01-01",
            "07000000104",
            "invalid-email"
        )


def test_invalid_phone(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].create_patient(
            clinic["receptionist"],
            "Invalid Patient",
            "2000-01-01",
            "abcdefg",
            "invalid@example.test"
        )


def test_future_date_of_birth(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].create_patient(
            clinic["receptionist"],
            "Invalid Patient",
            "2999-01-01",
            "07000000105",
            "future@example.test"
        )


def test_duplicate_email(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].create_patient(
            clinic["receptionist"],
            "Duplicate Patient",
            "2000-01-01",
            "07000000106",
            "patient1@example.test"
        )


def test_duplicate_phone(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].create_patient(
            clinic["receptionist"],
            "Duplicate Patient",
            "2000-01-01",
            "07000000101",
            "duplicate@example.test"
        )

def test_book_appointment(clinic):

    appointment = create_booking(clinic)

    assert appointment.appointment_id is not None

    assert appointment.status == "Scheduled"


def test_double_booking(clinic):

    appointment = create_booking(clinic)

    with pytest.raises(ValueError):

        clinic["logic"].book(
            clinic["receptionist"],
            clinic["patient2"],
            clinic["doctor1"],
            clinic["service"],
            appointment.date_time
        )


def test_past_appointment(clinic):

    with pytest.raises(ValueError):

        clinic["logic"].book(
            clinic["receptionist"],
            clinic["patient1"],
            clinic["doctor1"],
            clinic["service"],
            "2000-01-01 10:00"
        )


def test_cancel_appointment(clinic):

    appointment = create_booking(clinic)

    clinic["logic"].cancel(
        clinic["receptionist"],
        appointment.appointment_id
    )

    assert appointment.status == "Cancelled"


def test_complete_appointment(clinic):

    appointment = create_booking(clinic)

    clinic["logic"].complete(
        clinic["doctor"],
        appointment.appointment_id,
        "Fictional consultation notes",
        "Consultation completed",
        False
    )

    assert appointment.status == "Completed"

def test_view_consultation_record(clinic):

    from sqlalchemy import select, text
    from database import AppointmentRecord

    appointment = create_booking(clinic)
    appointment_id = appointment.appointment_id

    session = clinic["session"]
    dal = clinic["dal"]
    logic = clinic["logic"]

    assert appointment.patient_id == (
        clinic["patient"]["patient_id"]
    )

    result = logic.complete(
        clinic["doctor"],
        appointment_id,
        "Fictional test notes",
        "Follow-up required",
        True
    )

    assert result is not None

    print("\nAppointment ID:", appointment_id)
    print("Saved Record ID:", result.record_id)
    print("Saved Appointment ID:", result.appointment_id)
    print("Saved Notes:", result.notes)

    database_record = session.execute(
        text(
            "SELECT appointment_id, notes, outcome, follow_up "
            "FROM appointment_records "
            "WHERE appointment_id = :appointment_id"
        ),
        {"appointment_id": appointment_id}
    ).first()

    print("SQLite Record:", database_record)

    assert database_record is not None, (
        "Record was not saved in the SQLite database."
    )

    orm_record = session.scalar(
        select(AppointmentRecord).where(
            AppointmentRecord.appointment_id
            == appointment_id
        )
    )

    print("SQLAlchemy Record:", orm_record)

    assert orm_record is not None, (
        "SQLAlchemy could not retrieve the record."
    )

    dal_record = dal.get_record(appointment_id)

    print("Data Layer Record:", dal_record)

    assert dal_record is not None, (
        "Data access layer could not retrieve the record."
    )
    doctor_record = logic.view_record(
        clinic["doctor"],
        appointment_id
    )

    print("Doctor Record:", doctor_record)

    assert doctor_record is not None, (
        "Doctor could not access the consultation record."
    )
    patient_record = logic.view_record(
        clinic["patient"],
        appointment_id
    )

    print("Patient Record:", patient_record)

    assert patient_record is not None, (
        "Patient could not access the consultation record."
    )
    assert patient_record[0] == "Fictional test notes"
    assert patient_record[1] == "Follow-up required"
    assert patient_record[2] == "Yes"

def test_patient_cannot_register_patients(clinic):

    with pytest.raises(PermissionError):

        clinic["logic"].create_patient(
            clinic["patient"],
            "Unauthorized Patient",
            "2000-01-01",
            "07000000107",
            "unauthorized@example.test"
        )


def test_receptionist_cannot_delete_patient(clinic):

    with pytest.raises(PermissionError):

        clinic["logic"].delete_patient(
            clinic["receptionist"],
            clinic["patient2"]
        )


def test_doctor_only_sees_assigned_appointments(clinic):

    create_booking(clinic)

    clinic["logic"].book(
        clinic["receptionist"],
        clinic["patient2"],
        clinic["doctor2"],
        clinic["service"],
        future_date(4)
    )

    appointments = clinic["logic"].visible_appointments(
        clinic["doctor"]
    )

    assert len(appointments) == 1

    assert appointments[0][1] == "Test Patient"


def test_doctor_only_sees_assigned_patients(clinic):

    create_booking(clinic)

    patients = clinic["logic"].patients(
        clinic["doctor"]
    )

    assert len(patients) == 1

    assert patients[0][0] == clinic["patient1"]


def test_patient_only_sees_own_appointments(clinic):

    create_booking(clinic)

    clinic["logic"].book(
        clinic["receptionist"],
        clinic["patient2"],
        clinic["doctor2"],
        clinic["service"],
        future_date(4)
    )

    appointments = clinic["logic"].visible_appointments(
        clinic["patient"]
    )

    assert len(appointments) == 1

    assert appointments[0][1] == "Test Patient"


def test_patient_cannot_access_admin_reports(clinic):

    with pytest.raises(PermissionError):

        clinic["logic"].reports(
            clinic["patient"]
        )

def test_foreign_key_constraint(clinic):

    appointment = Appointment(
        patient_id=99999,
        staff_id=clinic["doctor1"],
        service_id=clinic["service"],
        date_time=future_date(),
        status="Scheduled"
    )

    with pytest.raises(IntegrityError):

        clinic["dal"].save(appointment)


def test_invalid_appointment_status(clinic):

    appointment = Appointment(
        patient_id=clinic["patient1"],
        staff_id=clinic["doctor1"],
        service_id=clinic["service"],
        date_time=future_date(),
        status="Invalid"
    )

    with pytest.raises(IntegrityError):

        clinic["dal"].save(appointment)


def test_negative_service_fee(clinic):

    with pytest.raises(IntegrityError):

        clinic["dal"].add_service(
            "Invalid Service",
            -50.00
        )


def test_delete_linked_patient(clinic):

    create_booking(clinic)

    with pytest.raises(ValueError):

        clinic["logic"].delete_patient(
            clinic["admin"],
            clinic["patient1"]
        )

def test_sql_patient_count(clinic):

    total = clinic["session"].scalar(
        select(func.count(Patient.patient_id))
    )

    assert total == 2


def test_admin_dashboard_statistics(clinic):

    create_booking(clinic)

    stats = clinic["logic"].dashboard(
        clinic["admin"]
    )

    assert stats["patients"] == 2

    assert stats["doctors"] == 2

    assert stats["services"] == 3

    assert stats["appointments"] == 1


def test_dashboard_updates_after_registration(clinic):

    before = clinic["logic"].dashboard(
        clinic["admin"]
    )

    clinic["logic"].create_patient(
        clinic["receptionist"],
        "New Patient",
        "2000-01-01",
        "07000000108",
        "dashboard@example.test"
    )

    after = clinic["logic"].dashboard(
        clinic["admin"]
    )

    assert after["patients"] == before["patients"] + 1


def test_doctor_dashboard_statistics(clinic):

    create_booking(clinic)

    stats = clinic["logic"].dashboard(
        clinic["doctor"]
    )

    assert stats["appointments"] == 1

    assert stats["patients"] == 1

    assert stats["scheduled"] == 1


def test_patient_dashboard_statistics(clinic):

    create_booking(clinic)

    stats = clinic["logic"].dashboard(
        clinic["patient"]
    )

    assert stats["upcoming"] == 1

    assert stats["completed"] == 0


def test_sql_group_by(clinic):

    create_booking(clinic)

    report = clinic["logic"].reports(
        clinic["admin"]
    )

    status_counts = dict(report["status"])

    assert status_counts["Scheduled"] == 1


def test_sql_join(clinic):

    create_booking(clinic)

    report = clinic["logic"].reports(
        clinic["admin"]
    )

    services = dict(report["popular"])

    assert services["General Consultation"] == 1


def test_sql_having(clinic):

    create_booking(clinic, days=3)

    create_booking(clinic, days=4)

    report = clinic["logic"].reports(
        clinic["admin"]
    )

    repeated = dict(report["repeated"])

    assert repeated["General Consultation"] == 2


def test_sql_aggregate_functions(clinic):

    report = clinic["logic"].reports(
        clinic["admin"]
    )

    minimum, maximum, average, total = report["fees"]

    assert minimum == 30.00

    assert maximum == 80.00

    assert average == pytest.approx(155 / 3)

    assert total == 155.00


def test_database_index_usage(clinic):

    plan = clinic["logic"].performance_plan(
        clinic["admin"]
    )

    details = " ".join(
        str(row) for row in plan
    )

    assert "idx_staff_datetime" in details
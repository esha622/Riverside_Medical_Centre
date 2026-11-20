from pathlib import Path
from datetime import date

from sqlalchemy import (
    create_engine, Column, Integer, String, Float,
    Text, Boolean, ForeignKey, CheckConstraint,
    Index, event
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()
DB_PATH = Path(__file__).resolve().parent / "riverside.db"

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)


@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, record):
    connection.execute("PRAGMA foreign_keys=ON")


SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Patient(Base):
    __tablename__ = "patients"

    patient_id = Column(Integer, primary_key=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    dob = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    registration_date = Column(
        String, nullable=False,
        default=lambda: date.today().isoformat()
    )

    appointments = relationship("Appointment", back_populates="patient")


class Staff(Base):
    __tablename__ = "healthcare_professionals"

    staff_id = Column(Integer, primary_key=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    role = Column(String, nullable=False)
    specialism = Column(String)

    appointments = relationship("Appointment", back_populates="staff")


class Service(Base):
    __tablename__ = "services"

    service_id = Column(Integer, primary_key=True)
    service_name = Column(String, unique=True, nullable=False)
    fee = Column(Float, nullable=False)

    __table_args__ = (
        CheckConstraint("fee >= 0", name="valid_service_fee"),
    )


class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id = Column(Integer, primary_key=True)
    patient_id = Column(
        Integer, ForeignKey("patients.patient_id"), nullable=False
    )
    staff_id = Column(
        Integer,
        ForeignKey("healthcare_professionals.staff_id"),
        nullable=False
    )
    service_id = Column(
        Integer, ForeignKey("services.service_id"), nullable=False
    )
    date_time = Column(String, nullable=False)
    status = Column(String, nullable=False, default="Scheduled")

    patient = relationship("Patient", back_populates="appointments")
    staff = relationship("Staff", back_populates="appointments")
    service = relationship("Service")
    record = relationship(
        "AppointmentRecord",
        back_populates="appointment",
        uselist=False
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('Scheduled', 'Completed', 'Cancelled')",
            name="valid_appointment_status"
        ),
        Index("idx_staff_datetime", "staff_id", "date_time"),
        Index("idx_patient_datetime", "patient_id", "date_time"),
    )


class AppointmentRecord(Base):
    __tablename__ = "appointment_records"

    record_id = Column(Integer, primary_key=True)
    appointment_id = Column(
        Integer,
        ForeignKey("appointments.appointment_id"),
        unique=True,
        nullable=False
    )
    notes = Column(Text, nullable=False)
    outcome = Column(String, nullable=False)
    follow_up = Column(Boolean, nullable=False, default=False)

    appointment = relationship(
        "Appointment", back_populates="record"
    )


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    display_name = Column(String, nullable=False)
    role = Column(String, nullable=False)

    patient_id = Column(
        Integer, ForeignKey("patients.patient_id"), unique=True
    )
    staff_id = Column(
        Integer,
        ForeignKey("healthcare_professionals.staff_id"),
        unique=True
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('Administrator', 'Doctor', "
            "'Receptionist', 'Patient')",
            name="valid_user_role"
        ),
    )


def start_database():
    Base.metadata.create_all(engine)
    return SessionLocal()


if __name__ == "__main__":
    session = start_database()
    print("Database ready:", DB_PATH)
    session.close()
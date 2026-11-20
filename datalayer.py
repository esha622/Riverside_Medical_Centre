from sqlalchemy import select, func, or_, text
from sqlalchemy.exc import SQLAlchemyError

from database import (
    Patient, Staff, Service,
    Appointment, AppointmentRecord, User
)


class ClinicDAL:

    def __init__(self, session):
        self.session = session

    def save(self, obj):
        try:
            self.session.add(obj)
            self.session.commit()
            self.session.refresh(obj)
            return obj
        except SQLAlchemyError:
            self.session.rollback()
            raise

    def get_user(self, username):
        return self.session.scalar(
            select(User).where(User.username == username)
        )

    def get_user_by_id(self, user_id):
        return self.session.get(User, user_id)

    def users(self):
        return self.session.scalars(
            select(User).order_by(User.user_id)
        ).all()

    def add_user(self, username, password_hash, name,
                 role, patient_id=None, staff_id=None):
        return self.save(User(
            username=username,
            password_hash=password_hash,
            display_name=name,
            role=role,
            patient_id=patient_id,
            staff_id=staff_id
        ))

    def patients(self, search=""):
        query = select(Patient)

        if search.strip():
            term = f"%{search.strip()}%"
            query = query.where(or_(
                Patient.first_name.ilike(term),
                Patient.last_name.ilike(term),
                Patient.email.ilike(term),
                Patient.phone.ilike(term)
            ))

        return self.session.scalars(
            query.order_by(Patient.patient_id.desc())
        ).all()

    def patient(self, patient_id):
        return self.session.get(Patient, int(patient_id))

    def add_patient(self, first, last, dob, phone, email):
        return self.save(Patient(
            first_name=first, last_name=last,
            dob=dob, phone=phone, email=email
        ))

    def update_patient(self, patient_id, first, last,
                       dob, phone, email):
        obj = self.patient(patient_id)
        if obj is None:
            raise ValueError("Patient not found.")

        obj.first_name = first
        obj.last_name = last
        obj.dob = dob
        obj.phone = phone
        obj.email = email
        return self.save(obj)

    def delete_patient(self, patient_id):
        obj = self.patient(patient_id)
        if obj is None:
            raise ValueError("Patient not found.")

        if obj.appointments:
            raise ValueError(
                "Cannot delete a patient with appointment history."
            )

        linked = self.session.scalar(
            select(User).where(User.patient_id == obj.patient_id)
        )
        if linked:
            raise ValueError("Patient has a linked login account.")

        try:
            self.session.delete(obj)
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise

    def staff(self):
        return self.session.scalars(
            select(Staff).order_by(Staff.staff_id)
        ).all()

    def staff_member(self, staff_id):
        return self.session.get(Staff, int(staff_id))

    def add_staff(self, first, last, role, specialism):
        return self.save(Staff(
            first_name=first, last_name=last,
            role=role, specialism=specialism
        ))

    def update_staff(self, staff_id, first, last,
                     role, specialism):
        obj = self.staff_member(staff_id)
        if obj is None:
            raise ValueError("Staff member not found.")

        obj.first_name = first
        obj.last_name = last
        obj.role = role
        obj.specialism = specialism
        return self.save(obj)

    def services(self):
        return self.session.scalars(
            select(Service).order_by(Service.service_name)
        ).all()

    def service(self, service_id):
        return self.session.get(Service, int(service_id))

    def add_service(self, name, fee):
        return self.save(Service(service_name=name, fee=fee))

    def update_service(self, service_id, name, fee):
        obj = self.service(service_id)
        if obj is None:
            raise ValueError("Service not found.")

        obj.service_name = name
        obj.fee = fee
        return self.save(obj)

    def appointment(self, appointment_id):
        return self.session.get(Appointment, int(appointment_id))

    def appointments(self, patient_id=None, staff_id=None,
                     status=None):
        query = select(Appointment)

        if patient_id is not None:
            query = query.where(
                Appointment.patient_id == patient_id
            )
        if staff_id is not None:
            query = query.where(
                Appointment.staff_id == staff_id
            )
        if status:
            query = query.where(Appointment.status == status)

        return self.session.scalars(
            query.order_by(Appointment.date_time.desc())
        ).all()

    def conflicts(self, patient_id, staff_id, date_time):
        return self.session.scalars(
            select(Appointment).where(
                Appointment.date_time == date_time,
                Appointment.status == "Scheduled",
                or_(
                    Appointment.patient_id == patient_id,
                    Appointment.staff_id == staff_id
                )
            )
        ).all()

    def add_appointment(self, patient_id, staff_id,
                        service_id, date_time):
        return self.save(Appointment(
            patient_id=patient_id,
            staff_id=staff_id,
            service_id=service_id,
            date_time=date_time,
            status="Scheduled"
        ))

    def set_appointment_status(self, appointment_id, status):
        obj = self.appointment(appointment_id)
        if obj is None:
            raise ValueError("Appointment not found.")

        obj.status = status
        return self.save(obj)

    def add_record(self, appointment_id, notes,
                   outcome, follow_up):
        appointment = self.appointment(appointment_id)
        if appointment is None:
            raise ValueError("Appointment not found.")

        record = appointment.record
        if record is None:
            record = AppointmentRecord(
                appointment_id=appointment_id
            )

        record.notes = notes
        record.outcome = outcome
        record.follow_up = follow_up
        appointment.status = "Completed"

        try:
            self.session.add(record)
            self.session.commit()
            return record
        except SQLAlchemyError:
            self.session.rollback()
            raise

    def report(self):
        status_counts = self.session.execute(
            select(
                Appointment.status,
                func.count(Appointment.appointment_id)
            ).group_by(Appointment.status)
        ).all()

        popular_services = self.session.execute(
            select(
                Service.service_name,
                func.count(Appointment.appointment_id)
            )
            .join(Appointment, Service.service_id ==
                  Appointment.service_id)
            .group_by(Service.service_id, Service.service_name)
            .order_by(func.count(
                Appointment.appointment_id
            ).desc())
        ).all()

        fee_stats = self.session.execute(
            select(
                func.min(Service.fee),
                func.max(Service.fee),
                func.avg(Service.fee),
                func.sum(Service.fee)
            )
        ).one()

        repeated_services = self.session.execute(
            select(
                Service.service_name,
                func.count(Appointment.appointment_id)
            )
            .join(Appointment, Service.service_id ==
                  Appointment.service_id)
            .group_by(Service.service_id, Service.service_name)
            .having(func.count(
                Appointment.appointment_id
            ) > 1)
        ).all()

        return {
            "patients": self.session.scalar(
                select(func.count(Patient.patient_id))
            ),
            "staff": self.session.scalar(
                select(func.count(Staff.staff_id))
            ),
            "appointments": self.session.scalar(
                select(func.count(Appointment.appointment_id))
            ),
            "services": self.session.scalar(
                select(func.count(Service.service_id))
            ),
            "status": status_counts,
            "popular": popular_services,
            "repeated": repeated_services,
            "fees": fee_stats
        }

    def query_plan(self):
        return self.session.execute(text(
            "EXPLAIN QUERY PLAN "
            "SELECT * FROM appointments "
            "WHERE staff_id = 1 ORDER BY date_time"
        )).all()
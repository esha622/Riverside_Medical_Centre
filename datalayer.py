from sqlalchemy import select, func, or_, text, case, String
from sqlalchemy.orm import joinedload
from datetime import datetime, date, timedelta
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

    def patients(self, search="", staff_id=None):
        query = select(Patient)
        if staff_id is not None:
            query = query.where(Patient.patient_id.in_(select(Appointment.patient_id).where(Appointment.staff_id == staff_id)))

        if search.strip():
            term = f"%{search.strip()}%"
            query = query.where(or_(
                (Patient.first_name + " " + Patient.last_name).ilike(term),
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
        query = select(Appointment).options(joinedload(Appointment.patient), joinedload(Appointment.staff), joinedload(Appointment.service))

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

        appointment_id = int(appointment_id)

        appointment = self.appointment(appointment_id)

        if appointment is None:
            raise ValueError("Appointment not found.")

        try:

            record = self.session.scalar(
                select(AppointmentRecord).where(
                    AppointmentRecord.appointment_id
                    == appointment_id
                )
            )

            if record is None:

                record = AppointmentRecord(
                    appointment_id=appointment_id,
                    notes=notes,
                    outcome=outcome,
                    follow_up=follow_up
                )

            else:

                record.notes = notes
                record.outcome = outcome
                record.follow_up = follow_up

            appointment.record = record
            appointment.status = "Completed"

            self.session.add(record)
            self.session.flush()
            self.session.commit()
            self.session.expire_all()
            saved_record = self.session.scalar(
                select(AppointmentRecord).where(
                    AppointmentRecord.appointment_id
                    == appointment_id
                )
            )

            if saved_record is None:
                raise RuntimeError(
                    "Consultation record could not be retrieved."
                )

            return saved_record

        except SQLAlchemyError:

            self.session.rollback()
            raise

    def get_record(self, appointment_id):
        """Retrieve the consultation record for an appointment."""
        return self.session.scalar(
            select(AppointmentRecord).where(
                AppointmentRecord.appointment_id == int(appointment_id)
            )
        )

    def statistics(self, patient_id=None, staff_id=None):
        today = date.today().isoformat()
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        a = Appointment
        query = select(
            func.count(a.appointment_id).label("appointments"),
            func.count(case((a.status == "Scheduled", 1))).label("scheduled"),
            func.count(case((a.status == "Completed", 1))).label("completed"),
            func.count(case((a.status == "Cancelled", 1))).label("cancelled"),
            func.count(case(((a.date_time >= today) & (a.date_time < tomorrow) & (a.status != "Cancelled"), 1))).label("today"),
            func.count(case(((a.date_time >= now) & (a.status == "Scheduled"), 1))).label("upcoming"),
            func.count(func.distinct(a.patient_id)).label("assigned_patients")
        )
        if patient_id is not None:
            query = query.where(a.patient_id == patient_id)
        if staff_id is not None:
            query = query.where(a.staff_id == staff_id)
        result = dict(self.session.execute(query).one()._mapping)
        result["today_appointments"] = result["today"]
        return result

    def count_records(self, model):
        return self.session.scalar(select(func.count()).select_from(model))

    def directory_counts(self):
        return {"patients": self.count_records(Patient),
                "staff": self.count_records(Staff),
                "services": self.count_records(Service),
                "accounts": self.count_records(User),
                "doctors": self.session.scalar(select(func.count()).select_from(Staff).where(Staff.role == "Doctor"))}

    def report(self):
        a = Appointment
        count = func.count(a.appointment_id)
        status = select(a.status, count).group_by(a.status)
        popular = (select(Service.service_name, count)
                   .join(a, Service.service_id == a.service_id)
                   .where(a.status != "Cancelled")
                   .group_by(Service.service_id, Service.service_name)
                   .order_by(count.desc(), Service.service_name))
        doctors = (select(Staff.first_name + " " + Staff.last_name + " (#" + func.cast(Staff.staff_id, String) + ")", count)
                   .join(a, Staff.staff_id == a.staff_id)
                   .where(a.status != "Cancelled")
                   .group_by(Staff.staff_id, Staff.first_name, Staff.last_name)
                   .order_by(count.desc()))
        fees = select(func.min(Service.fee), func.max(Service.fee), func.avg(Service.fee), func.sum(Service.fee))
        result = self.statistics()
        result.update(self.directory_counts())
        for key, query in [("status", status), ("popular", popular), ("repeated", popular.having(count > 1)), ("by_doctor", doctors)]:
            result[key] = [tuple(row) for row in self.session.execute(query)]
        result["fees"] = tuple(self.session.execute(fees).one())
        return result

    def query_plan(self, staff_id=None):
        if staff_id is None:
            staff_id = self.session.scalar(select(Staff.staff_id).where(Staff.role == "Doctor").order_by(Staff.staff_id).limit(1))
        if staff_id is None:
            return []
        return [tuple(row) for row in self.session.execute(text(
            "EXPLAIN QUERY PLAN SELECT * FROM appointments WHERE staff_id = :staff_id ORDER BY date_time"
        ), {"staff_id": staff_id})]
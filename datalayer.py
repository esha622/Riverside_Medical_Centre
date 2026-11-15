from sqlalchemy import func
from database import Patient, Staff, Service, Appointment, AppointmentRecord

class ClinicDAL:
    def __init__(self, session):
        self.session = session

    # --- CREATE ---
    def add_patient(self, first_name, last_name, dob, phone, email):
        new_patient = Patient(
            first_name=first_name,
            last_name=last_name,
            dob=dob,
            phone=phone,
            email=email
        )
        self.session.add(new_patient)
        self.session.commit()
        return new_patient

    def add_appointment(self, patient_id, staff_id, service_id, date_time):
        new_appt = Appointment(
            patient_id=patient_id,
            staff_id=staff_id,
            service_id=service_id,
            date_time=date_time
        )
        self.session.add(new_appt)
        self.session.commit()
        return new_appt

    # --- READ ---
    def get_all_patients(self):
        return self.session.query(Patient).order_by(Patient.last_name.asc()).all()

    def get_patient_by_id(self, patient_id):
        return self.session.query(Patient).filter_by(patient_id=patient_id).first()

    def get_all_staff(self):
        return self.session.query(Staff).all()

    def get_all_services(self):
        return self.session.query(Service).all()

    # --- UPDATE ---
    def update_appointment_status(self, appointment_id, new_status):
        appt = self.session.query(Appointment).filter_by(appointment_id=appointment_id).first()
        if appt:
            appt.status = new_status
            self.session.commit()
            return True
        return False

    # --- DELETE ---
    def delete_patient(self, patient_id):
        patient = self.get_patient_by_id(patient_id)
        if patient:
            self.session.delete(patient)
            self.session.commit()
            return True
        return False

    # --- ADVANCED QUERIES (Add inside ClinicDAL class) ---
    def get_full_appointment_list(self):
        # Multi-table JOIN across Appointments, Patients, Staff, and Services
        results = (
            self.session.query(
                Appointment.appointment_id,
                Patient.first_name,
                Patient.last_name,
                Staff.last_name,
                Service.service_name,
                Appointment.date_time,
                Appointment.status
            )
            .join(Patient, Appointment.patient_id == Patient.patient_id)
            .join(Staff, Appointment.staff_id == Staff.staff_id)
            .join(Service, Appointment.service_id == Service.service_id)
            .order_by(Appointment.date_time.asc())
            .all()
        )
        return results

    def get_appointments_per_doctor(self):
        # Aggregate query using COUNT and GROUP BY
        results = (
            self.session.query(
                Staff.last_name,
                Staff.specialism,
                func.count(Appointment.appointment_id)
            )
            .join(Appointment, Staff.staff_id == Appointment.staff_id)
            .group_by(Staff.staff_id)
            .all()
        )
        return results
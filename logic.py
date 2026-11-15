from datetime import datetime
from sqlalchemy.exc import IntegrityError

class ClinicLogic:
    def __init__(self, dal):
        self.dal = dal

    def register_patient(self, first_name, last_name, dob, phone, email):
        # 1. Check for empty fields
        if first_name.strip() == "" or last_name.strip() == "":
            return False, "First name and last name are required."
        
        if "@" not in email:
            return False, "Please enter a valid email address."

        # 2. Check DOB format
        try:
            datetime.strptime(dob, "%Y-%m-%d")
        except ValueError:
            return False, "Date of Birth must be YYYY-MM-DD (e.g., 1995-05-20)."

        # 3. Try saving to database and catch duplicate phone/email errors
        try:
            patient = self.dal.add_patient(first_name, last_name, dob, phone, email)
            return True, f"Patient registered! New ID is {patient.patient_id}."
        except IntegrityError:
            self.dal.session.rollback()
            return False, "Error: A patient with that phone or email already exists."

    def schedule_appointment(self, patient_id, staff_id, service_id, date_time):
        # 1. Validate date and time format
        try:
            appt_dt = datetime.strptime(date_time, "%Y-%m-%d %H:%M")
        except ValueError:
            return False, "Date/Time must be YYYY-MM-DD HH:MM (e.g., 2026-12-01 14:30)."

        # 2. Prevent booking in the past
        if appt_dt < datetime.now():
            return False, "Cannot book an appointment in the past."

        # 3. Check if doctor is already booked at that time
        existing_appts = self.dal.get_full_appointment_list()
        for appt in existing_appts:
            # appt[5] is date_time, appt[6] is status
            if appt[5] == date_time and appt[6] == "Scheduled":
                return False, "That time slot is already taken."

        # 4. Save appointment (catches invalid Patient/Staff/Service IDs via Foreign Key)
        try:
            appt = self.dal.add_appointment(patient_id, staff_id, service_id, date_time)
            return True, f"Appointment booked! ID: {appt.appointment_id}"
        except IntegrityError:
            self.dal.session.rollback()
            return False, "Invalid Patient ID, Staff ID, or Service ID."

    def fetch_patients_securely(self, user_role):
        # Security & Privacy Rule: Only Admin and Doctor can view full patient list
        if user_role not in ["Admin", "Doctor"]:
            return False, "ACCESS DENIED: Receptionists cannot view full patient records."
        
        patients = self.dal.get_all_patients()
        return True, patients

from datetime import datetime, date
from sqlalchemy.exc import IntegrityError


class ClinicLogic:
    """
    Business Logic Layer for Riverside Medical Centre.

    Responsibilities:
    - Validate patient information
    - Enforce role-based permissions
    - Prevent invalid appointments
    - Prevent conflicting bookings
    - Coordinate database operations through the DAL
    - Provide information for dashboard pages
    """

    def __init__(self, dal):
        self.dal = dal

    # ==========================================
    # 1. HELPER METHODS
    # ==========================================

    def _role(self, user):
        """Get the role of the logged-in user."""

        if not isinstance(user, dict):
            raise PermissionError(
                "You must log in to access this feature."
            )

        role = user.get("role", "")

        if role == "Admin":
            return "Administrator"

        return role

    def _require_role(self, user, allowed_roles):
        """Check whether the user has permission."""

        role = self._role(user)

        if role not in allowed_roles:
            raise PermissionError(
                "Access denied. Your account does not "
                "have permission for this action."
            )

    def _patient_id(self, user):
        """Get the patient ID linked to a patient account."""

        self._require_role(user, ["Patient"])

        patient_id = user.get("patient_id")

        if patient_id is None:
            raise PermissionError(
                "Your account is not linked to a patient record."
            )

        return int(patient_id)

    def _staff_id(self, user):
        """Get the staff ID linked to a doctor account."""

        self._require_role(user, ["Doctor"])

        staff_id = user.get("staff_id")

        if staff_id is None:
            raise PermissionError(
                "Your account is not linked to a staff record."
            )

        return int(staff_id)

    def _validate_patient(
        self, first_name, last_name, dob, phone, email
    ):
        """Validate patient details before saving."""

        first_name = first_name.strip()
        last_name = last_name.strip()
        phone = phone.strip()
        email = email.strip().lower()

        if not first_name or not last_name:
            raise ValueError(
                "First name and last name are required."
            )

        if not email or "@" not in email:
            raise ValueError(
                "Please enter a valid email address."
            )

        if not phone:
            raise ValueError(
                "Phone number is required."
            )

        try:
            birth_date = datetime.strptime(
                dob, "%Y-%m-%d"
            ).date()
        except ValueError:
            raise ValueError(
                "Date of birth must use YYYY-MM-DD."
            )

        if birth_date > date.today():
            raise ValueError(
                "Date of birth cannot be in the future."
            )

        return (
            first_name,
            last_name,
            dob,
            phone,
            email
        )

    # ==========================================
    # 2. PATIENT REGISTRATION
    # ==========================================

    def register_patient(
        self, first_name, last_name, dob, phone, email
    ):
        """
        Compatibility method for your original code.

        Returns:
            (True, message) on success
            (False, message) on failure
        """

        try:
            details = self._validate_patient(
                first_name,
                last_name,
                dob,
                phone,
                email
            )

            patient = self.dal.add_patient(*details)

            return (
                True,
                f"Patient registered successfully! "
                f"Patient ID: {patient.patient_id}"
            )

        except IntegrityError:
            self.dal.session.rollback()

            return (
                False,
                "A patient with this email or phone "
                "number already exists."
            )

        except ValueError as error:
            return False, str(error)

    def create_patient(
        self, user, full_name, email, phone, dob
    ):
        """
        Create a patient from the dashboard.
        """

        self._require_role(
            user,
            ["Administrator", "Receptionist"]
        )

        name_parts = full_name.strip().split(maxsplit=1)

        if len(name_parts) != 2:
            raise ValueError(
                "Enter both first name and last name."
            )

        first_name, last_name = name_parts

        details = self._validate_patient(
            first_name,
            last_name,
            dob,
            phone,
            email
        )

        try:
            return self.dal.add_patient(*details)

        except IntegrityError:
            self.dal.session.rollback()

            raise ValueError(
                "This email or phone number "
                "is already registered."
            )

    def list_patients(self, user, search=""):
        """
        Return patient information for authorised staff.

        Expected output:
        (ID, Full Name, Email, Phone, DOB)
        """

        self._require_role(
            user,
            ["Administrator", "Receptionist", "Doctor"]
        )

        patients = self.dal.get_all_patients()

        results = []

        for patient in patients:

            full_name = (
                f"{patient.first_name} "
                f"{patient.last_name}"
            )

            if search:
                term = search.lower()

                if (
                    term not in full_name.lower()
                    and term not in patient.email.lower()
                ):
                    continue

            results.append((
                patient.patient_id,
                full_name,
                patient.email,
                patient.phone,
                patient.dob
            ))

        return results

    def update_patient(
        self, user, patient_id,
        full_name, email, phone, dob
    ):
        """Update an existing patient."""

        self._require_role(
            user,
            ["Administrator", "Receptionist"]
        )

        name_parts = full_name.strip().split(maxsplit=1)

        if len(name_parts) != 2:
            raise ValueError(
                "Enter both first name and last name."
            )

        details = self._validate_patient(
            name_parts[0],
            name_parts[1],
            dob,
            phone,
            email
        )

        try:
            return self.dal.update_patient(
                patient_id,
                *details
            )

        except IntegrityError:
            self.dal.session.rollback()

            raise ValueError(
                "Email or phone number already exists."
            )

    def delete_patient(self, user, patient_id):
        """Delete a patient if permitted."""

        self._require_role(
            user,
            ["Administrator"]
        )

        return self.dal.delete_patient(patient_id)

    # ==========================================
    # 3. ORIGINAL SECURE PATIENT ACCESS
    # ==========================================

    def fetch_patients_securely(self, user_role):
        """
        Keep the original method for compatibility.

        Full patient-directory access is limited
        to Administrator and Doctor here.
        Receptionist booking access is handled
        separately through list_patients().
        """

        if user_role not in [
            "Admin", "Administrator", "Doctor"
        ]:
            return (
                False,
                "ACCESS DENIED: You cannot access "
                "the full patient directory."
            )

        return True, self.dal.get_all_patients()

    # ==========================================
    # 4. APPOINTMENT VALIDATION
    # ==========================================

    def _validate_appointment_time(self, date_time):

        try:
            appointment_time = datetime.strptime(
                date_time,
                "%Y-%m-%d %H:%M"
            )

        except ValueError:
            raise ValueError(
                "Date and time must use "
                "YYYY-MM-DD HH:MM."
            )

        if appointment_time <= datetime.now():
            raise ValueError(
                "Cannot book an appointment in the past."
            )

        return appointment_time

    def _check_booking_conflicts(
        self, patient_id, staff_id, date_time
    ):
        """
        Check whether the doctor or patient already
        has an appointment at the exact same time.

        Note:
        Duration-based overlap checking will require
        a duration field or a defined slot policy.
        """

        appointments = self.dal.get_full_appointment_list()

        for row in appointments:

            # This method expects the DAL to return:
            # (appointment_id, patient_id, staff_id,
            #  service_id, patient_name, date_time,
            #  status)
            existing_patient_id = int(row[1])
            existing_staff_id = int(row[2])
            existing_time = str(row[5])
            existing_status = str(row[6])

            if existing_status not in [
                "Scheduled", "Booked"
            ]:
                continue

            if existing_time != date_time:
                continue

            if existing_staff_id == int(staff_id):
                raise ValueError(
                    "This doctor already has an "
                    "appointment at that time."
                )

            if existing_patient_id == int(patient_id):
                raise ValueError(
                    "This patient already has an "
                    "appointment at that time."
                )

    # ==========================================
    # 5. ORIGINAL APPOINTMENT METHOD
    # ==========================================

    def schedule_appointment(
        self, patient_id, staff_id,
        service_id, date_time
    ):
        """
        Compatibility method for your original GUI.
        Returns (success, message).
        """

        try:
            self._validate_appointment_time(date_time)

            self._check_booking_conflicts(
                patient_id,
                staff_id,
                date_time
            )

            appointment = self.dal.add_appointment(
                patient_id,
                staff_id,
                service_id,
                date_time
            )

            return (
                True,
                f"Appointment booked successfully! "
                f"ID: {appointment.appointment_id}"
            )

        except IntegrityError:
            self.dal.session.rollback()

            return (
                False,
                "Invalid patient, staff or service ID."
            )

        except ValueError as error:
            return False, str(error)

    # ==========================================
    # 6. DASHBOARD BOOKING METHOD
    # ==========================================

    def book(
        self, user, patient_id,
        staff_id, service_id, date_time
    ):
        """Book an appointment with role checks."""

        self._require_role(
            user,
            ["Administrator", "Receptionist", "Patient"]
        )

        if self._role(user) == "Patient":
            patient_id = self._patient_id(user)

        if patient_id is None:
            raise ValueError(
                "A valid patient is required."
            )

        self._validate_appointment_time(date_time)

        self._check_booking_conflicts(
            patient_id,
            staff_id,
            date_time
        )

        try:
            return self.dal.add_appointment(
                patient_id,
                staff_id,
                service_id,
                date_time
            )

        except IntegrityError:
            self.dal.session.rollback()

            raise ValueError(
                "Unable to create appointment. "
                "Check the selected IDs."
            )

    # ==========================================
    # 7. APPOINTMENT LISTING
    # ==========================================

    def list_appointments(self, user):
        """
        Return appointments appropriate for the role.

        Expected display format:
        (ID, Patient, Doctor, Service, Date, Status)
        """

        role = self._role(user)

        rows = self.dal.get_appointment_dashboard_rows()

        if role == "Patient":

            patient_id = self._patient_id(user)

            rows = [
                row for row in rows
                if int(row[6]) == patient_id
            ]

        elif role == "Doctor":

            staff_id = self._staff_id(user)

            rows = [
                row for row in rows
                if int(row[7]) == staff_id
            ]

        elif role not in [
            "Administrator", "Receptionist"
        ]:
            raise PermissionError(
                "You cannot view appointments."
            )

        return [
            row[:6]
            for row in rows
        ]

    # ==========================================
    # 8. CANCEL APPOINTMENT
    # ==========================================

    def cancel(self, user, appointment_id):

        self._require_role(
            user,
            ["Administrator", "Receptionist", "Patient"]
        )

        appointment = self.dal.get_appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError(
                "Appointment not found."
            )

        if self._role(user) == "Patient":

            if appointment.patient_id != self._patient_id(user):
                raise PermissionError(
                    "You can only cancel your own appointments."
                )

        if appointment.status == "Completed":
            raise ValueError(
                "Completed appointments cannot be cancelled."
            )

        return self.dal.update_appointment_status(
            appointment_id,
            "Cancelled"
        )

    # ==========================================
    # 9. COMPLETE CONSULTATION
    # ==========================================

    def complete(
        self, user, appointment_id,
        outcome, follow_up
    ):

        self._require_role(user, ["Doctor"])

        appointment = self.dal.get_appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError(
                "Appointment not found."
            )

        if appointment.staff_id != self._staff_id(user):
            raise PermissionError(
                "You cannot complete another "
                "doctor's appointment."
            )

        if appointment.status == "Cancelled":
            raise ValueError(
                "Cancelled appointments cannot be completed."
            )

        if not outcome.strip():
            raise ValueError(
                "Consultation outcome is required."
            )

        return self.dal.save_appointment_record(
            appointment_id,
            outcome.strip(),
            follow_up.strip()
        )

    # ==========================================
    # 10. VIEW APPOINTMENT RECORD
    # ==========================================

    def view_record(self, user, appointment_id):

        self._require_role(
            user,
            ["Doctor", "Patient"]
        )

        appointment = self.dal.get_appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError(
                "Appointment not found."
            )

        if self._role(user) == "Doctor":

            if appointment.staff_id != self._staff_id(user):
                raise PermissionError(
                    "You cannot view this record."
                )

        if self._role(user) == "Patient":

            if appointment.patient_id != self._patient_id(user):
                raise PermissionError(
                    "You cannot view another patient's record."
                )

        return self.dal.get_appointment_record(
            appointment_id
        )

    # ==========================================
    # 11. SERVICES
    # ==========================================

    def list_services(self, user):

        self._require_role(
            user,
            [
                "Administrator", "Receptionist",
                "Doctor", "Patient"
            ]
        )

        services = self.dal.get_all_services()

        return [
            (
                service.service_id,
                service.service_name,
                service.fee
            )
            for service in services
        ]

    def add_service(self, user, name, fee):

        self._require_role(
            user, ["Administrator"]
        )

        if not name.strip():
            raise ValueError(
                "Service name is required."
            )

        try:
            fee = float(fee)
        except ValueError:
            raise ValueError(
                "Service fee must be a number."
            )

        if fee < 0:
            raise ValueError(
                "Service fee cannot be negative."
            )

        return self.dal.add_service(
            name.strip(),
            fee
        )

    def update_service(
        self, user, service_id, name, fee
    ):

        self._require_role(
            user, ["Administrator"]
        )

        if not name.strip():
            raise ValueError(
                "Service name is required."
            )

        try:
            fee = float(fee)
        except ValueError:
            raise ValueError(
                "Service fee must be numeric."
            )

        if fee < 0:
            raise ValueError(
                "Service fee cannot be negative."
            )

        return self.dal.update_service(
            service_id,
            name.strip(),
            fee
        )

    # ==========================================
    # 12. HEALTHCARE PROFESSIONALS
    # ==========================================

    def list_professionals(self, user):

        self._require_role(
            user,
            [
                "Administrator", "Receptionist",
                "Doctor", "Patient"
            ]
        )

        professionals = self.dal.get_all_staff()

        return [
            (
                staff.staff_id,
                f"{staff.first_name} {staff.last_name}",
                staff.role,
                staff.specialism or ""
            )
            for staff in professionals
            if staff.role.lower() == "doctor"
        ]

    # ==========================================
    # 13. USER ACCOUNTS
    # ==========================================

    def list_users(self, user):

        self._require_role(
            user, ["Administrator"]
        )

        return self.dal.get_user_rows()

    def create_user(
        self, user, username,
        password, role, full_name
    ):

        self._require_role(
            user, ["Administrator"]
        )

        if not username.strip():
            raise ValueError(
                "Username is required."
            )

        if len(password) < 8:
            raise ValueError(
                "Password must have at least 8 characters."
            )

        if role not in [
            "Administrator", "Doctor",
            "Receptionist", "Patient"
        ]:
            raise ValueError(
                "Invalid account role."
            )

        return self.dal.create_user(
            username.strip(),
            password,
            role,
            full_name.strip()
        )

    # ==========================================
    # 14. DASHBOARD STATISTICS
    # ==========================================

    def dashboard(self, user):

        role = self._role(user)

        if role == "Administrator":

            return self.dal.get_admin_dashboard_stats()

        if role in [
            "Doctor", "Patient", "Receptionist"
        ]:

            appointments = self.list_appointments(user)

            booked = sum(
                1 for row in appointments
                if row[5] in ["Scheduled", "Booked"]
            )

            completed = sum(
                1 for row in appointments
                if row[5] == "Completed"
            )

            return {
                "appointments": len(appointments),
                "booked": booked,
                "completed": completed
            }

        raise PermissionError(
            "Unknown user role."
        )
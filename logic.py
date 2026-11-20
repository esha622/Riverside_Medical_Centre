import os
import hmac
import hashlib
import re

from datetime import datetime, date
from sqlalchemy.exc import IntegrityError

def hash_password(password):
    """
    Convert a password into a secure hash.
    The original password is never stored.
    """

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    salt = os.urandom(16)
    iterations = 260000

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations
    )

    return (
        f"{iterations}${salt.hex()}${hashed.hex()}"
    )


def verify_password(password, stored_hash):
    """
    Verify an entered password against its stored hash.
    """

    try:
        iterations, salt, expected_hash = stored_hash.split("$")

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            int(iterations)
        )

        return hmac.compare_digest(
            calculated_hash,
            bytes.fromhex(expected_hash)
        )

    except (ValueError, AttributeError, TypeError):
        return False
class ClinicLogic:

    def __init__(self, dal):
        """
        Connect business logic to the data access layer.
        """
        self.dal = dal

    def login(self, username, password):
        """
        Authenticate a user using the database.
        """

        account = self.dal.get_user(username.strip())

        if account is None:
            raise ValueError("Invalid username or password.")

        if not verify_password(
            password,
            account.password_hash
        ):
            raise ValueError("Invalid username or password.")

        return {
            "id": account.user_id,
            "name": account.display_name,
            "role": account.role,
            "patient_id": account.patient_id,
            "staff_id": account.staff_id
        }

    def require(self, user, allowed_roles):
        """
        Check whether the logged-in user has permission.
        """

        if not user or "id" not in user:
            raise PermissionError("Please log in first.")

        account = self.dal.get_user_by_id(user["id"])

        if account is None:
            raise PermissionError("User account not found.")

        if account.role not in allowed_roles:
            raise PermissionError(
                "ACCESS DENIED: You do not have permission."
            )

        return account

    def validate_patient(self, name, dob, phone, email):
        """
        Validate patient details before saving.
        """

        parts = name.strip().split(maxsplit=1)

        if len(parts) != 2:
            raise ValueError(
                "Please enter both first and last name."
            )

        first_name = parts[0]
        last_name = parts[1]

        try:
            birth_date = datetime.strptime(
                dob.strip(), "%Y-%m-%d"
            ).date()

        except ValueError:
            raise ValueError(
                "Date of birth must be YYYY-MM-DD."
            )

        if birth_date > date.today():
            raise ValueError(
                "Date of birth cannot be in the future."
            )

        if not re.fullmatch(
            r"[+\d\s()\-]{7,22}",
            phone.strip()
        ):
            raise ValueError(
                "Please enter a valid phone number."
            )

        if not re.fullmatch(
            r"[^\s@]+@[^\s@]+\.[^\s@]+",
            email.strip()
        ):
            raise ValueError(
                "Please enter a valid email address."
            )

        return (
            first_name,
            last_name,
            dob.strip(),
            phone.strip(),
            email.strip().lower()
        )

    def patients(self, user, search=""):
        """
        Retrieve patients according to user permissions.
        """

        account = self.require(
            user,
            ("Administrator", "Receptionist", "Doctor")
        )

        records = self.dal.patients(search)

        # Doctors can only see patients assigned to them.
        if account.role == "Doctor":

            if account.staff_id is None:
                raise PermissionError(
                    "Doctor account is not linked to staff."
                )

            allowed_patient_ids = {
                appointment.patient_id
                for appointment in self.dal.appointments(
                    staff_id=account.staff_id
                )
            }

            records = [
                patient
                for patient in records
                if patient.patient_id in allowed_patient_ids
            ]

        return [
            (
                patient.patient_id,
                f"{patient.first_name} {patient.last_name}",
                patient.dob,
                patient.phone,
                patient.email,
                patient.registration_date
            )
            for patient in records
        ]

    def create_patient(self, user, name, dob, phone, email):
        """
        Register a new patient.
        """

        self.require(
            user,
            ("Administrator", "Receptionist")
        )

        details = self.validate_patient(
            name, dob, phone, email
        )

        try:
            return self.dal.add_patient(*details)

        except IntegrityError:
            raise ValueError(
                "A patient with this phone or email already exists."
            )

    def update_patient(
        self, user, patient_id, name, dob, phone, email
    ):
        """
        Update an existing patient.
        """

        self.require(
            user,
            ("Administrator", "Receptionist")
        )

        details = self.validate_patient(
            name, dob, phone, email
        )

        try:
            return self.dal.update_patient(
                patient_id, *details
            )

        except IntegrityError:
            raise ValueError(
                "Phone number or email already exists."
            )

    def delete_patient(self, user, patient_id):
        """
        Delete a patient only if no linked history exists.
        """

        self.require(user, ("Administrator",))

        self.dal.delete_patient(patient_id)

    def staff(self, user):
        """
        Retrieve healthcare professionals.
        """

        self.require(user, ("Administrator",))

        return [
            (
                member.staff_id,
                f"{member.first_name} {member.last_name}",
                member.role,
                member.specialism or ""
            )
            for member in self.dal.staff()
        ]

    def doctors(self, user):
        """
        Retrieve doctors for appointment booking.
        """

        self.require(
            user,
            (
                "Administrator",
                "Receptionist",
                "Doctor",
                "Patient"
            )
        )

        return [
            (
                member.staff_id,
                f"{member.first_name} {member.last_name}"
            )
            for member in self.dal.staff()
            if member.role == "Doctor"
        ]

    def create_staff(
        self, user, name, role, specialism
    ):
        """
        Add a new healthcare professional.
        """

        self.require(user, ("Administrator",))

        parts = name.strip().split(maxsplit=1)

        if len(parts) != 2:
            raise ValueError(
                "Please enter the staff member's full name."
            )

        if role not in (
            "Doctor", "Nurse", "Receptionist"
        ):
            raise ValueError("Invalid staff role.")

        return self.dal.add_staff(
            parts[0],
            parts[1],
            role,
            specialism.strip()
        )

    def update_staff(
        self, user, staff_id, name, role, specialism
    ):
        """
        Update healthcare professional details.
        """

        self.require(user, ("Administrator",))

        parts = name.strip().split(maxsplit=1)

        if len(parts) != 2:
            raise ValueError(
                "Please enter the staff member's full name."
            )

        if role not in (
            "Doctor", "Nurse", "Receptionist"
        ):
            raise ValueError("Invalid staff role.")

        existing = self.dal.staff_member(staff_id)

        if existing is None:
            raise ValueError("Staff member not found.")

        if existing.role == "Doctor" and role != "Doctor":

            appointments = self.dal.appointments(
                staff_id=existing.staff_id
            )

            if appointments:
                raise ValueError(
                    "Cannot change this doctor's role because "
                    "appointments are linked to their record."
                )

        return self.dal.update_staff(
            staff_id,
            parts[0],
            parts[1],
            role,
            specialism.strip()
        )
    def services(self, user):
        """
        Retrieve available medical services.
        """

        self.require(
            user,
            (
                "Administrator",
                "Receptionist",
                "Doctor",
                "Patient"
            )
        )

        return [
            (
                service.service_id,
                service.service_name,
                f"{service.fee:.2f}"
            )
            for service in self.dal.services()
        ]

    def save_service(
        self, user, name, fee, service_id=None
    ):
        """
        Add or update a medical service.
        """

        self.require(user, ("Administrator",))

        if not name.strip():
            raise ValueError(
                "Service name cannot be empty."
            )

        try:
            amount = float(fee)

        except (ValueError, TypeError):
            raise ValueError(
                "Service fee must be a number."
            )

        if not (0 <= amount < float("inf")):
            raise ValueError(
                "Service fee must be a finite, non-negative number."
            )

        try:
            if service_id is not None:
                return self.dal.update_service(
                    service_id,
                    name.strip(),
                    amount
                )

            return self.dal.add_service(
                name.strip(),
                amount
            )

        except IntegrityError:
            raise ValueError(
                "A service with this name already exists."
            )

    def visible_appointments(self, user):
        """
        Retrieve appointments based on logged-in role.
        """

        account = self.require(
            user,
            (
                "Administrator",
                "Receptionist",
                "Doctor",
                "Patient"
            )
        )

        if account.role == "Doctor":

            if account.staff_id is None:
                raise PermissionError(
                    "Doctor account is not linked to staff."
                )

            appointments = self.dal.appointments(
                staff_id=account.staff_id
            )

        elif account.role == "Patient":

            if account.patient_id is None:
                raise PermissionError(
                    "Patient account is not linked to a patient."
                )

            appointments = self.dal.appointments(
                patient_id=account.patient_id
            )

        else:
            appointments = self.dal.appointments()

        return [
            (
                appointment.appointment_id,

                (
                    f"{appointment.patient.first_name} "
                    f"{appointment.patient.last_name}"
                ),

                (
                    f"{appointment.staff.first_name} "
                    f"{appointment.staff.last_name}"
                ),

                appointment.service.service_name,

                appointment.date_time,

                appointment.status
            )
            for appointment in appointments
        ]

    def book(
        self,
        user,
        patient_id,
        staff_id,
        service_id,
        date_time
    ):
        """
        Book a new appointment.
        """

        account = self.require(
            user,
            (
                "Administrator",
                "Receptionist",
                "Patient"
            )
        )
        if account.role == "Patient":
            patient_id = account.patient_id

        try:
            patient_id = int(patient_id)
            staff_id = int(staff_id)
            service_id = int(service_id)

        except (ValueError, TypeError):
            raise ValueError(
                "Please select a patient, doctor and service."
            )

        patient = self.dal.patient(patient_id)

        if patient is None:
            raise ValueError("Patient does not exist.")

        doctor = self.dal.staff_member(staff_id)

        if doctor is None or doctor.role != "Doctor":
            raise ValueError(
                "Please select a valid doctor."
            )

        service = self.dal.service(service_id)

        if service is None:
            raise ValueError(
                "Please select a valid service."
            )

        try:
            appointment_date = datetime.strptime(
                date_time.strip(),
                "%Y-%m-%d %H:%M"
            )

        except ValueError:
            raise ValueError(
                "Appointment date must be YYYY-MM-DD HH:MM."
            )

        if appointment_date <= datetime.now():
            raise ValueError(
                "Cannot book an appointment in the past."
            )

        # Normalise the date/time before checking conflicts.
        formatted_date = appointment_date.strftime(
            "%Y-%m-%d %H:%M"
        )

        conflicts = self.dal.conflicts(
            patient_id,
            staff_id,
            formatted_date
        )

        if conflicts:
            raise ValueError(
                "This doctor or patient already has an "
                "appointment at the selected time."
            )

        try:
            return self.dal.add_appointment(
                patient_id,
                staff_id,
                service_id,
                formatted_date
            )

        except IntegrityError:
            raise ValueError(
                "Unable to book appointment. "
                "Please check the selected records."
            )

    def cancel(self, user, appointment_id):
        """
        Cancel an appointment without deleting its history.
        """

        account = self.require(
            user,
            (
                "Administrator",
                "Receptionist",
                "Patient"
            )
        )

        appointment = self.dal.appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError(
                "Appointment not found."
            )

        if account.role == "Patient":

            if appointment.patient_id != account.patient_id:
                raise PermissionError(
                    "You cannot cancel another patient's appointment."
                )

        if appointment.status != "Scheduled":
            raise ValueError(
                "Only scheduled appointments can be cancelled."
            )

        return self.dal.set_appointment_status(
            appointment_id,
            "Cancelled"
        )

    def complete(
        self,
        user,
        appointment_id,
        notes,
        outcome,
        follow_up
    ):
        """
        Allow a doctor to complete their own appointment.
        """

        account = self.require(
            user, ("Doctor",)
        )

        appointment = self.dal.appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError(
                "Appointment not found."
            )

        if appointment.staff_id != account.staff_id:
            raise PermissionError(
                "This appointment is not assigned to you."
            )

        if appointment.status != "Scheduled":
            raise ValueError(
                "Only scheduled appointments can be completed."
            )

        if not notes.strip():
            raise ValueError(
                "Consultation notes are required."
            )

        if not outcome.strip():
            raise ValueError(
                "Consultation outcome is required."
            )

        return self.dal.add_record(
            appointment_id,
            notes.strip(),
            outcome.strip(),
            bool(follow_up)
        )

    def view_record(self, user, appointment_id):
        """
        Allow doctors and patients to access
        only authorised consultation records.
        """

        account = self.require(
            user,
            ("Doctor", "Patient")
        )

        appointment = self.dal.appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError(
                "Appointment not found."
            )

        if account.role == "Doctor":

            if appointment.staff_id != account.staff_id:
                raise PermissionError(
                    "You cannot access this consultation record."
                )

        elif account.role == "Patient":

            if appointment.patient_id != account.patient_id:
                raise PermissionError(
                    "You cannot access another patient's record."
                )

        record = appointment.record

        if record is None:
            return None

        return (
            record.notes,
            record.outcome,
            "Yes" if record.follow_up else "No"
        )
    def accounts(self, user):
        """
        Administrator can view registered user accounts.
        Password hashes are never returned.
        """

        self.require(
            user, ("Administrator",)
        )

        return [
            (
                account.user_id,
                account.username,
                account.display_name,
                account.role,
                account.patient_id or "",
                account.staff_id or ""
            )
            for account in self.dal.users()
        ]

    def create_account(
        self,
        user,
        username,
        password,
        name,
        role,
        linked_id=""
    ):
        """
        Administrator creates a new login account.
        """

        self.require(
            user, ("Administrator",)
        )

        valid_roles = (
            "Administrator",
            "Doctor",
            "Receptionist",
            "Patient"
        )

        if role not in valid_roles:
            raise ValueError(
                "Invalid user role."
            )

        if not username.strip():
            raise ValueError(
                "Username is required."
            )

        if not name.strip():
            raise ValueError(
                "Display name is required."
            )

        patient_id = None
        staff_id = None
        if role == "Patient":

            if not linked_id:
                raise ValueError(
                    "Patient ID is required."
                )

            patient = self.dal.patient(linked_id)

            if patient is None:
                raise ValueError(
                    "Patient ID does not exist."
                )

            patient_id = patient.patient_id

        if role == "Doctor":

            if not linked_id:
                raise ValueError(
                    "Doctor Staff ID is required."
                )

            doctor = self.dal.staff_member(linked_id)

            if doctor is None or doctor.role != "Doctor":
                raise ValueError(
                    "Please enter a valid doctor Staff ID."
                )

            staff_id = doctor.staff_id

        encrypted_password = hash_password(password)

        try:
            return self.dal.add_user(
                username.strip(),
                encrypted_password,
                name.strip(),
                role,
                patient_id,
                staff_id
            )

        except IntegrityError:
            raise ValueError(
                "Username or linked patient/staff account "
                "already exists."
            )

    def dashboard(self, user):
        """
        Return dashboard statistics according to role.
        """

        account = self.require(
            user,
            (
                "Administrator",
                "Receptionist",
                "Doctor",
                "Patient"
            )
        )
        if account.role == "Administrator":
            return self.dal.report()

        appointments = self.visible_appointments(user)

        return {
            "appointments": len(appointments),

            "scheduled": sum(
                appointment[5] == "Scheduled"
                for appointment in appointments
            ),

            "completed": sum(
                appointment[5] == "Completed"
                for appointment in appointments
            )
        }
    
    def performance_plan(self, user):
        """
        Administrator can inspect the SQLite query plan.
        """

        self.require(
            user, ("Administrator",)
        )

        return self.dal.query_plan()
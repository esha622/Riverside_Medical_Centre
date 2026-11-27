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

    return f"{iterations}${salt.hex()}${hashed.hex()}"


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
        Connect the business logic to the data access layer.
        """

        self.dal = dal

    def login(self, username, password):
        """
        Authenticate a user using database records.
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
        Check whether the logged-in user has permission
        to perform an operation.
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
        Validate patient information before saving it.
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
                dob.strip(),
                "%Y-%m-%d"
            ).date()

        except ValueError:
            raise ValueError(
                "Date of birth must be YYYY-MM-DD."
            )

        if birth_date > date.today():
            raise ValueError(
                "Date of birth cannot be in the future."
            )

        phone = phone.strip()

        if not re.fullmatch(
            r"[+\d\s()\-]{7,22}",
            phone
        ):
            raise ValueError(
                "Please enter a valid phone number."
            )

        digits = re.sub(r"\D", "", phone)

        if not 7 <= len(digits) <= 15:
            raise ValueError(
                "Phone number must contain 7 to 15 digits."
            )

        email = email.strip().lower()

        if not re.fullmatch(
            r"[^\s@]+@[^\s@]+\.[^\s@]+",
            email
        ):
            raise ValueError(
                "Please enter a valid email address."
            )

        return (
            first_name,
            last_name,
            birth_date.strftime("%Y-%m-%d"),
            phone,
            email
        )

    def patients(self, user, search=""):
        """
        Retrieve patient records according to user permissions.
        """

        account = self.require(
            user,
            ("Administrator", "Receptionist", "Doctor")
        )

        records = self.dal.patients(search)

        # Doctors can only see their assigned patients.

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

    def list_patients(self, user, search=""):
        """
        Compatibility method for dashboard pages.
        """

        return self.patients(user, search)

    def search_patients(self, user, search=""):
        """
        Search authorised patient records.
        """

        return self.patients(user, search)

    def create_patient(self, user, name, dob, phone, email):
        """
        Register a new patient.
        """

        self.require(
            user,
            ("Administrator", "Receptionist")
        )

        details = self.validate_patient(
            name,
            dob,
            phone,
            email
        )

        try:
            return self.dal.add_patient(*details)

        except IntegrityError:
            raise ValueError(
                "A patient with this phone or email already exists."
            )

    def add_patient(self, user, name, dob, phone, email):
        """
        Compatibility method for patient registration.
        """

        return self.create_patient(
            user,
            name,
            dob,
            phone,
            email
        )

    def update_patient(
        self,
        user,
        patient_id,
        name,
        dob,
        phone,
        email
    ):
        """
        Update an existing patient record.
        """

        self.require(
            user,
            ("Administrator", "Receptionist")
        )

        patient_id = int(patient_id)

        if self.dal.patient(patient_id) is None:
            raise ValueError("Patient not found.")

        details = self.validate_patient(
            name,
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
            raise ValueError(
                "Phone number or email already exists."
            )

    def delete_patient(self, user, patient_id):
        """
        Delete a patient only when linked records permit it.
        """

        self.require(user, ("Administrator",))

        patient_id = int(patient_id)

        if self.dal.patient(patient_id) is None:
            raise ValueError("Patient not found.")

        appointments = self.dal.appointments(
            patient_id=patient_id
        )

        if appointments:
            raise ValueError(
                "Cannot delete a patient with appointment history."
            )

        try:
            return self.dal.delete_patient(patient_id)

        except IntegrityError:
            raise ValueError(
                "Cannot delete this patient because "
                "other records are linked to the patient."
            )

    # ======================================================
    # HEALTHCARE PROFESSIONAL MANAGEMENT
    # ======================================================

    def staff(self, user):
        """
        Retrieve healthcare professionals.
        Administrator access only.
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

    def list_staff(self, user):
        """
        Compatibility method for the staff dashboard.
        """

        return self.staff(user)

    def doctors(self, user):
        """
        Retrieve doctors available for appointment booking.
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

    def list_doctors(self, user):
        """
        Compatibility method for doctor selection.
        """

        return self.doctors(user)

    def create_staff(
        self,
        user,
        name,
        role,
        specialism
    ):
        """
        Register a new healthcare professional.
        """

        self.require(user, ("Administrator",))

        parts = name.strip().split(maxsplit=1)

        if len(parts) != 2:
            raise ValueError(
                "Please enter the staff member's full name."
            )

        if role not in (
            "Doctor",
            "Nurse",
            "Receptionist"
        ):
            raise ValueError("Invalid staff role.")

        return self.dal.add_staff(
            parts[0],
            parts[1],
            role,
            specialism.strip()
        )

    def add_staff(
        self,
        user,
        name,
        role,
        specialism
    ):
        """
        Compatibility method for staff registration.
        """

        return self.create_staff(
            user,
            name,
            role,
            specialism
        )

    def update_staff(
        self,
        user,
        staff_id,
        name,
        role,
        specialism
    ):
        """
        Update healthcare professional information.
        """

        self.require(user, ("Administrator",))

        staff_id = int(staff_id)

        parts = name.strip().split(maxsplit=1)

        if len(parts) != 2:
            raise ValueError(
                "Please enter the staff member's full name."
            )

        if role not in (
            "Doctor",
            "Nurse",
            "Receptionist"
        ):
            raise ValueError("Invalid staff role.")

        existing = self.dal.staff_member(staff_id)

        if existing is None:
            raise ValueError("Staff member not found.")

        if existing.role == "Doctor" and role != "Doctor":

            appointments = self.dal.appointments(
                staff_id=staff_id
            )

            if appointments:
                raise ValueError(
                    "Cannot change this doctor's role because "
                    "appointments are linked to their record."
                )

            linked_accounts = [
                account
                for account in self.dal.users()
                if account.staff_id == staff_id
                and account.role == "Doctor"
            ]

            if linked_accounts:
                raise ValueError(
                    "Cannot change this doctor's role while "
                    "a doctor login account is linked."
                )

        return self.dal.update_staff(
            staff_id,
            parts[0],
            parts[1],
            role,
            specialism.strip()
        )

    # ======================================================
    # MEDICAL SERVICE MANAGEMENT
    # ======================================================

    def services(self, user):
        """
        Retrieve available medical services and their fees.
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

    def list_services(self, user):
        """
        Compatibility method for service tables.
        """

        return self.services(user)

    def save_service(
        self,
        user,
        name,
        fee,
        service_id=None
    ):
        """
        Create or update a medical service.
        """

        self.require(user, ("Administrator",))

        name = name.strip()

        if not name:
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
                "Service fee must be a finite, "
                "non-negative number."
            )

        amount = round(amount, 2)

        try:

            if service_id is not None:

                service_id = int(service_id)

                if self.dal.service(service_id) is None:
                    raise ValueError("Service not found.")

                return self.dal.update_service(
                    service_id,
                    name,
                    amount
                )

            return self.dal.add_service(
                name,
                amount
            )

        except IntegrityError:
            raise ValueError(
                "A service with this name already exists."
            )

    def add_service(self, user, name, fee):
        """
        Compatibility method for adding services.
        """

        return self.save_service(
            user,
            name,
            fee
        )

    def update_service(
        self,
        user,
        service_id,
        name,
        fee
    ):
        """
        Compatibility method for updating services.
        """

        return self.save_service(
            user,
            name,
            fee,
            service_id
        )

    def visible_appointments(self, user):
        """
        Retrieve appointments according to the user's role.

        Administrator: All appointments.
        Receptionist: All appointments.
        Doctor: Assigned appointments only.
        Patient: Own appointments only.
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

    def list_appointments(self, user):
        """
        Compatibility method used by the redesigned dashboards.

        All role-based restrictions are preserved.
        """

        return self.visible_appointments(user)

    def appointments(self, user):
        """
        Alternative appointment retrieval method.
        """

        return self.visible_appointments(user)

    def book(
        self,
        user,
        patient_id,
        staff_id,
        service_id,
        date_time
    ):
        """
        Book an appointment after checking permissions,
        valid records, appointment dates and conflicts.
        """

        account = self.require(
            user,
            (
                "Administrator",
                "Receptionist",
                "Patient"
            )
        )

        # Patients can only book appointments for themselves.

        if account.role == "Patient":

            if account.patient_id is None:
                raise PermissionError(
                    "Patient account is not linked to a patient."
                )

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

        except (ValueError, AttributeError):
            raise ValueError(
                "Appointment date must be YYYY-MM-DD HH:MM."
            )

        if appointment_date <= datetime.now():
            raise ValueError(
                "Cannot book an appointment in the past."
            )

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

    def book_appointment(
        self,
        user,
        patient_id,
        staff_id,
        service_id,
        date_time
    ):
        """
        Compatibility method for appointment booking forms.
        """

        return self.book(
            user,
            patient_id,
            staff_id,
            service_id,
            date_time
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

        appointment_id = int(appointment_id)

        appointment = self.dal.appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError("Appointment not found.")

        if account.role == "Patient":

            if account.patient_id is None:
                raise PermissionError(
                    "Patient account is not linked."
                )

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

    def cancel_appointment(self, user, appointment_id):
        """
        Compatibility method for cancellation buttons.
        """

        return self.cancel(
            user,
            appointment_id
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
        Allow doctors to complete their assigned consultations.
        """

        account = self.require(
            user,
            ("Doctor",)
        )

        if account.staff_id is None:
            raise PermissionError(
                "Doctor account is not linked to staff."
            )

        appointment_id = int(appointment_id)

        appointment = self.dal.appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError("Appointment not found.")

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

        # Convert checkbox or dropdown values safely.

        if isinstance(follow_up, str):

            value = follow_up.strip().lower()

            if value in ("yes", "true", "1"):
                follow_up = True

            elif value in ("no", "false", "0", ""):
                follow_up = False

            else:
                raise ValueError(
                    "Please select a valid follow-up option."
                )

        else:
            follow_up = bool(follow_up)

        try:
            return self.dal.add_record(
                appointment_id,
                notes.strip(),
                outcome.strip(),
                follow_up
            )

        except IntegrityError:
            raise ValueError(
                "Unable to save the consultation record. "
                "A record may already exist."
            )

    def complete_appointment(
        self,
        user,
        appointment_id,
        notes,
        outcome,
        follow_up
    ):
        """
        Compatibility method for the doctor dashboard.
        """

        return self.complete(
            user,
            appointment_id,
            notes,
            outcome,
            follow_up
        )

    def view_record(self, user, appointment_id):
        """
        Retrieve authorised consultation records.

        Doctors can access their assigned consultations.
        Patients can access their own consultations.
        """

        account = self.require(
            user,
            ("Doctor", "Patient")
        )

        appointment_id = int(appointment_id)

        appointment = self.dal.appointment(
            appointment_id
        )

        if appointment is None:
            raise ValueError("Appointment not found.")

        if account.role == "Doctor":

            if account.staff_id is None:
                raise PermissionError(
                    "Doctor account is not linked to staff."
                )

            if appointment.staff_id != account.staff_id:
                raise PermissionError(
                    "You cannot access this consultation record."
                )

        elif account.role == "Patient":

            if account.patient_id is None:
                raise PermissionError(
                    "Patient account is not linked."
                )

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

    def get_record(self, user, appointment_id):
        """
        Compatibility method for consultation records.
        """

        return self.view_record(
            user,
            appointment_id
        )

    def get_appointment_record(
        self,
        user,
        appointment_id
    ):
        """
        Retrieve an authorised appointment record.
        """

        return self.view_record(
            user,
            appointment_id
        )

    def view_appointment_record(
        self,
        user,
        appointment_id
    ):
        """
        Alternative consultation retrieval method.
        """

        return self.view_record(
            user,
            appointment_id
        )

    def accounts(self, user):
        """
        Retrieve registered user accounts.

        Password hashes are never returned to the UI.
        """

        self.require(
            user,
            ("Administrator",)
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

    def list_accounts(self, user):
        """
        Compatibility method for the accounts dashboard.
        """

        return self.accounts(user)

    def list_users(self, user):
        """
        Alternative account retrieval method.
        """

        return self.accounts(user)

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
        Create a secure login account.
        """

        self.require(
            user,
            ("Administrator",)
        )

        valid_roles = (
            "Administrator",
            "Doctor",
            "Receptionist",
            "Patient"
        )

        username = username.strip()
        name = name.strip()
        role = role.strip()

        if role not in valid_roles:
            raise ValueError("Invalid user role.")

        if not username:
            raise ValueError("Username is required.")

        if not name:
            raise ValueError("Display name is required.")

        if self.dal.get_user(username) is not None:
            raise ValueError(
                "This username already exists."
            )

        patient_id = None
        staff_id = None

        if role in ("Patient", "Doctor"):

            try:
                linked_id = int(linked_id)

            except (ValueError, TypeError):
                raise ValueError(
                    "Please enter a valid linked record ID."
                )

            if linked_id <= 0:
                raise ValueError(
                    "Linked record ID must be positive."
                )

        if role == "Patient":

            patient = self.dal.patient(linked_id)

            if patient is None:
                raise ValueError(
                    "Patient ID does not exist."
                )

            patient_id = patient.patient_id

            for account in self.dal.users():

                if account.patient_id == patient_id:
                    raise ValueError(
                        "This patient already has a login account."
                    )

        elif role == "Doctor":

            doctor = self.dal.staff_member(linked_id)

            if doctor is None or doctor.role != "Doctor":
                raise ValueError(
                    "Please enter a valid doctor Staff ID."
                )

            staff_id = doctor.staff_id

            for account in self.dal.users():

                if account.staff_id == staff_id:
                    raise ValueError(
                        "This doctor already has a login account."
                    )

        else:

            if str(linked_id or "").strip():
                raise ValueError(
                    "A linked patient or doctor ID is not "
                    "required for this account role."
                )

        encrypted_password = hash_password(password)

        try:
            return self.dal.add_user(
                username,
                encrypted_password,
                name,
                role,
                patient_id,
                staff_id
            )

        except IntegrityError:
            raise ValueError(
                "Username or linked patient/staff account "
                "already exists."
            )

    def add_account(
        self,
        user,
        username,
        password,
        name,
        role,
        linked_id=""
    ):
        """
        Compatibility method for account creation forms.
        """

        return self.create_account(
            user,
            username,
            password,
            name,
            role,
            linked_id
        )

    def create_user(
        self,
        user,
        username,
        password,
        name,
        role,
        linked_id=""
    ):
        """
        Alternative account creation method.
        """

        return self.create_account(
            user,
            username,
            password,
            name,
            role,
            linked_id
        )

    def dashboard(self, user):
        """
        Return meaningful dashboard statistics based
        on the logged-in user's role.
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

        appointments = self.visible_appointments(user)

        today = date.today().isoformat()

        scheduled = sum(
            appointment[5] == "Scheduled"
            for appointment in appointments
        )

        completed = sum(
            appointment[5] == "Completed"
            for appointment in appointments
        )

        cancelled = sum(
            appointment[5] == "Cancelled"
            for appointment in appointments
        )

        today_appointments = sum(
            str(appointment[4])[:10] == today
            for appointment in appointments
        )

        upcoming = 0

        for appointment in appointments:

            if appointment[5] != "Scheduled":
                continue

            try:
                appointment_date = datetime.fromisoformat(
                    str(appointment[4])
                )

                if appointment_date >= datetime.now():
                    upcoming += 1

            except (ValueError, TypeError):
                continue

        statistics = {
            "appointments": len(appointments),
            "scheduled": scheduled,
            "completed": completed,
            "cancelled": cancelled,
            "today": today_appointments,
            "today_appointments": today_appointments,
            "upcoming": upcoming
        }

        if account.role == "Administrator":
            report = dict(self.dal.report())

            report.update(statistics)

            report["patients"] = len(
                self.patients(user)
            )

            report["staff"] = len(
                self.staff(user)
            )

            report["doctors"] = len(
                self.doctors(user)
            )

            report["services"] = len(
                self.services(user)
            )

            report["accounts"] = len(
                self.accounts(user)
            )

            return report

        elif account.role == "Receptionist":

            statistics["patients"] = len(
                self.patients(user)
            )

            statistics["doctors"] = len(
                self.doctors(user)
            )

            statistics["services"] = len(
                self.services(user)
            )

        elif account.role == "Doctor":

            statistics["patients"] = len(
                self.patients(user)
            )

        return statistics

    def get_dashboard_stats(self, user):
        """
        Compatibility method for dashboard summary cards.
        """

        return self.dashboard(user)

    def dashboard_stats(self, user):
        """
        Alternative dashboard statistics method.
        """

        return self.dashboard(user)

    def reports(self, user):
        """
        Retrieve administrative reports.
        """

        self.require(
            user,
            ("Administrator",)
        )

        return self.dashboard(user)

    def get_reports(self, user):
        """
        Compatibility method for the reports dashboard.
        """

        return self.reports(user)

    def performance_plan(self, user):
        """
        Retrieve SQLite query execution information.

        This is intended for technical evaluation and
        database performance testing.
        """

        self.require(
            user,
            ("Administrator",)
        )

        return self.dal.query_plan()
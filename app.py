import tkinter as tk
from database import start_database, Patient, Staff, Service, Appointment
from datalayer import ClinicDAL
import datalayer
from logic import ClinicLogic
from gui import RiversideGUI

def insert_synthetic_data(session):
    # Only insert if database is empty
    if session.query(Staff).count() == 0:
        # Synthetic Doctors
        doc1 = Staff(first_name="Sarah", last_name="Jenkins", role="GP", specialism="General Practice")
        doc2 = Staff(first_name="David", last_name="Patel", role="Specialist", specialism="Cardiology")
        
        # Synthetic Services
        srv1 = Service(service_name="General Consultation", fee=45.00)
        srv2 = Service(service_name="Heart Screening", fee=110.00)
        
        # Synthetic Patients
        pat1 = Patient(first_name="Oliver", last_name="TwTwist", dob="1988-04-12", phone="07700900001", email="oliver@example.com")
        pat2 = Patient(first_name="Amelia", last_name="Pond", dob="1992-11-23", phone="07700900002", email="amelia@example.com")
        
        session.add_all([doc1, doc2, srv1, srv2, pat1, pat2])
        session.commit()

        # Sample Appointment
        appt1 = Appointment(patient_id=1, staff_id=1, service_id=1, date_time="2026-12-15 10:00", status="Scheduled")
        session.add(appt1)
        session.commit()
        print("Synthetic test data added.")

def main():
    # 1. Layer 1: Database
    session = start_database()
    insert_synthetic_data(session)

    # 2. Layer 2: Data Access Layer
    dal = ClinicDAL(session)

    # 3. Layer 3: Business Logic Layer
    logic = ClinicLogic(datalayer)

    # 4. Layer 4: Presentation Layer (GUI)
    root = tk.Tk()
    app = RiversideGUI(root, logic)
    root.mainloop()

if __name__ == "__main__":
    main()
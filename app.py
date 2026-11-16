import tkinter as tk
from database import start_database, Staff, Service
from datalayer import ClinicDAL
from logic import ClinicLogic
from gui import RiversideGUI

def setup_clinic_catalog(session):
    if session.query(Staff).count() == 0:
        doc1 = Staff(first_name="Sarah", last_name="Jenkins", role="GP", specialism="General Practice")
        doc2 = Staff(first_name="David", last_name="Patel", role="Specialist", specialism="Cardiology")
        doc3 = Staff(first_name="Emily", last_name="Chen", role="Dentist", specialism="Dental Care")

        srv1 = Service(service_name="General Consultation", fee=45.00)
        srv2 = Service(service_name="Cardiology Checkup", fee=110.00)
        srv3 = Service(service_name="Dental Screening", fee=65.00)

        session.add_all([doc1, doc2, doc3, srv1, srv2, srv3])
        session.commit()

def main():
    session = start_database()
    setup_clinic_catalog(session)

    dal = ClinicDAL(session)
    logic = ClinicLogic(dal)

    root = tk.Tk()
    app = RiversideGUI(root, logic)
    root.mainloop()

if __name__ == "__main__":
    main()
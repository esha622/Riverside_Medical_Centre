from sqlalchemy import create_engine, Column, Integer, String, Float, Text, Boolean, ForeignKey, event
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Create the base class for SQLAlchemy models
Base = declarative_base()

# 1. Patients Table
class Patient(Base):
    __tablename__ = 'patients'
    
    patient_id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    dob = Column(String, nullable=False)        # Format: YYYY-MM-DD
    phone = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    
    # Link to appointments
    appointments = relationship("Appointment", back_populates="patient")

# 2. Healthcare Professionals Table
class Staff(Base):
    __tablename__ = 'healthcare_professionals'
    
    staff_id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    role = Column(String, nullable=False)       # e.g., Doctor, Nurse
    specialism = Column(String)                 # e.g., General Practice, Cardiology
    
    appointments = relationship("Appointment", back_populates="staff")

# 3. Services Table (Separated to satisfy 3NF - no transitive dependencies)
class Service(Base):
    __tablename__ = 'services'
    
    service_id = Column(Integer, primary_key=True, autoincrement=True)
    service_name = Column(String, unique=True, nullable=False)
    fee = Column(Float, nullable=False)

# 4. Appointments Table
class Appointment(Base):
    __tablename__ = 'appointments'
    
    appointment_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey('patients.patient_id'), nullable=False)
    staff_id = Column(Integer, ForeignKey('healthcare_professionals.staff_id'), nullable=False)
    service_id = Column(Integer, ForeignKey('services.service_id'), nullable=False)
    date_time = Column(String, nullable=False)  # Format: YYYY-MM-DD HH:MM
    status = Column(String, default="Scheduled")
    
    patient = relationship("Patient", back_populates="appointments")
    staff = relationship("Staff", back_populates="appointments")
    service = relationship("Service")
    record = relationship("AppointmentRecord", back_populates="appointment", uselist=False)

# 5. Appointment Records Table (Clinical outcomes & notes)
class AppointmentRecord(Base):
    __tablename__ = 'appointment_records'
    
    record_id = Column(Integer, primary_key=True, autoincrement=True)
    appointment_id = Column(Integer, ForeignKey('appointments.appointment_id'), unique=True, nullable=False)
    notes = Column(Text, nullable=False)
    outcome = Column(String, nullable=False)
    follow_up = Column(Boolean, default=False)
    
    appointment = relationship("Appointment", back_populates="record")

# Function to connect to SQLite and create tables
def start_database():
    engine = create_engine('sqlite:///riverside.db', echo=False)
    
    # Turn on foreign key enforcement in SQLite
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()
        
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()

if __name__ == "__main__":
    session = start_database()
    print("Database and tables created successfully!")
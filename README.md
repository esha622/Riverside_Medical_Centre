
# Riverside Medical Centre

CPS7003 Database Systems — Assessment 2

## Project Overview

A database-driven clinic management application
developed using Python, Tkinter, SQLite and SQLAlchemy.

The application uses synthetic healthcare data.

## Features

- Role-based login
- Patient registration and management
- Healthcare professional management
- Service management
- Appointment booking and cancellation
- Doctor consultation records
- Patient appointment history
- Database reports and aggregate queries
- Input validation and database constraints

## Four-Layer Architecture

1. Presentation: gui.py and pages/
2. Business Logic: logic.py
3. Data Access: datalayer.py
4. Database: database.py and SQLite

## Setup

Create a virtual environment:

    python3 -m venv venv

Activate:

    source venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

For a new empty database, create demonstration data:

    python seed.py

Start the application:

    python app.py

Run automated tests:

    python -m pytest -q

## Demo Accounts

Administrator: admin / Admin@12345
Doctor: doctor / Doctor@12345
Receptionist: reception / Reception@12345
Patient: patient / Patient@12345

## Database Entities

- Patients
- Healthcare professionals
- Services
- Appointments
- Appointment records
- Users (supporting authentication table)

## Important Notes

All demonstration records are fictional.

This is an academic prototype, not a production
healthcare application.

The database schema must be migrated when upgrading
an existing SQLite database.

## Known Limitations

- Appointment conflicts currently check identical
  start times rather than overlapping durations.
- Concurrent appointment booking is not fully protected.
- Audit logging and production-level security are
  outside the current implementation.
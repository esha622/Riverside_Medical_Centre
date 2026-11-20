import tkinter as tk

from database import start_database
from logic import ClinicLogic
from gui import RiversideGUI

# Import the actual DAL class from datalayer.py
# Example: from datalayer import ClinicDAL


def main():

    # 1. Connect to SQLite
    session = start_database()

    # 2. Create the Data Access Layer
    # dal = ClinicDAL(session)

    # 3. Create Business Logic
    # logic = ClinicLogic(dal)

    # 4. Create the GUI
    root = tk.Tk()

    # 5. Connect GUI with Business Logic
    # RiversideGUI(root, logic)

    # 6. Start application
    try:
        root.mainloop()
    finally:
        session.close()


if __name__ == "__main__":
    main()
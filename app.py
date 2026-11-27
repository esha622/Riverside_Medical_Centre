import tkinter as tk

from database import start_database
from datalayer import ClinicDAL
from logic import ClinicLogic
from gui import RiversideGUI


def main():

    session = start_database()

    try:

        root = tk.Tk()

        dal = ClinicDAL(session)

        logic = ClinicLogic(dal)

        RiversideGUI(root, logic)

        root.mainloop()

    finally:

        session.close()


if __name__ == "__main__":
    main()
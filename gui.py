
import tkinter as tk
from tkinter import ttk, messagebox
from pages.admin import show_admin
from pages.doctor import show_doctor
from pages.receptionist import receptionist
from pages.patient import show_patient

DEMO_USERS = {
    "Administrator": {
        "username": "admin1",
        "password": "Admin@123"
    },
    "Doctor": {
        "username": "doctor1",
        "password": "Doctor@123"
    },
    "Receptionist": {
        "username": "reception1",
        "password": "Reception@123"
    },
    "Patient": {
        "username": "patient1",
        "password": "Patient@123"
    }
}


class RiversideGUI:

    def __init__(self, root):

        self.root = root

        # Main window settings
        self.root.title("Riverside Medical Centre")
        self.root.geometry("1100x720")
        self.root.minsize(850, 550)

        # Store login information
        self.selected_role = None
        self.current_user = None

        # Set up Tkinter styles
        self.setup_styles()

        # Main container
        self.main_frame = ttk.Frame(
            self.root,
            padding=25
        )

        self.main_frame.pack(
            fill="both",
            expand=True
        )

        # Display the first screen
        self.show_welcome()

    def setup_styles(self):

        self.style = ttk.Style()

        self.style.theme_use("clam")

        self.style.configure(
            "Title.TLabel",
            font=("Arial", 25, "bold")
        )

        self.style.configure(
            "Heading.TLabel",
            font=("Arial", 17, "bold")
        )

        self.style.configure(
            "Subtitle.TLabel",
            font=("Arial", 12)
        )

        self.style.configure(
            "TButton",
            font=("Arial", 11),
            padding=10
        )

    def clear_screen(self):

        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_welcome(self):

        self.clear_screen()

        # Reset previous login information
        self.selected_role = None
        self.current_user = None

        ttk.Label(
            self.main_frame,
            text="Riverside Medical Centre",
            style="Title.TLabel"
        ).pack(pady=(35, 10))

        ttk.Label(
            self.main_frame,
            text="Healthcare Management System",
            style="Subtitle.TLabel"
        ).pack(pady=10)

        ttk.Label(
            self.main_frame,
            text="Select your role to continue",
            style="Heading.TLabel"
        ).pack(pady=25)

        # Role selection buttons
        roles = [
            "Administrator",
            "Doctor",
            "Receptionist",
            "Patient"
        ]

        for role in roles:

            ttk.Button(
                self.main_frame,
                text=role,
                width=30,
                command=lambda r=role: self.show_login(r)
            ).pack(pady=8)

        ttk.Label(
            self.main_frame,
            text="Riverside Medical Centre | Demo System",
            foreground="gray"
        ).pack(side="bottom", pady=15)

    def show_login(self, role):

        self.clear_screen()

        self.selected_role = role
        self.current_user = None

        ttk.Label(
            self.main_frame,
            text=f"{role} Login",
            style="Title.TLabel"
        ).pack(pady=(40, 15))

        ttk.Label(
            self.main_frame,
            text="Enter your username and password",
            style="Subtitle.TLabel"
        ).pack(pady=5)

        login_frame = ttk.Frame(
            self.main_frame,
            padding=20
        )

        login_frame.pack(pady=15)

        # Username field
        ttk.Label(
            login_frame,
            text="Username"
        ).pack(anchor="w", pady=5)

        username_entry = ttk.Entry(
            login_frame,
            width=35
        )

        username_entry.pack(pady=5)

        # Password field
        ttk.Label(
            login_frame,
            text="Password"
        ).pack(anchor="w", pady=5)

        password_entry = ttk.Entry(
            login_frame,
            width=35,
            show="*"
        )

        password_entry.pack(pady=5)

        # Login function
        def check_login():

            username = username_entry.get().strip()
            password = password_entry.get()

            # Check empty fields
            if not username or not password:

                messagebox.showwarning(
                    "Missing Information",
                    "Please enter your username and password."
                )

                return

            # Get credentials for selected role
            account = DEMO_USERS[self.selected_role]

            # Validate login
            if (
                username == account["username"]
                and password == account["password"]
            ):

                self.current_user = {
                    "username": username,
                    "role": self.selected_role
                }

                # Open the correct dashboard
                self.show_dashboard()

            else:

                messagebox.showerror(
                    "Login Failed",
                    "Incorrect username or password."
                )

                password_entry.delete(0, tk.END)

        ttk.Button(
            login_frame,
            text="Login",
            width=25,
            command=check_login
        ).pack(pady=(20, 10))

        # Back button
        ttk.Button(
            login_frame,
            text="Back to Role Selection",
            width=25,
            command=self.show_welcome
        ).pack(pady=5)

        # Press Enter to log in
        password_entry.bind(
            "<Return>",
            lambda event: check_login()
        )

        username_entry.focus_set()

    def show_dashboard(self):

        # Do not open dashboards without login
        if self.current_user is None:
            self.show_welcome()
            return

        self.clear_screen()

        header = ttk.Frame(self.main_frame)
        header.pack(fill="x", pady=(0, 15))

        ttk.Label(
            header,
            text="Riverside Medical Centre",
            style="Heading.TLabel"
        ).pack(side="left")

        # Logout button
        ttk.Button(
            header,
            text="Logout",
            command=self.logout
        ).pack(side="right")

        # Display logged-in user
        ttk.Label(
            self.main_frame,
            text=(
                f"Welcome, {self.current_user['username']}  "
                f"|  Role: {self.selected_role}"
            ),
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=5)

        # Divider
        ttk.Separator(
            self.main_frame,
            orient="horizontal"
        ).pack(fill="x", pady=10)

        # Container for the selected dashboard
        dashboard_frame = ttk.Frame(
            self.main_frame
        )

        dashboard_frame.pack(
            fill="both",
            expand=True
        )

        # Open dashboard based on user role
        if self.selected_role == "Administrator":

            show_admin(
                dashboard_frame,
                self.current_user
            )

        elif self.selected_role == "Doctor":

            show_doctor(
                dashboard_frame,
                self.current_user
            )

        elif self.selected_role == "Receptionist":

            show_receptionist(
                dashboard_frame,
                self.current_user
            )

        elif self.selected_role == "Patient":

            show_patient(
                dashboard_frame,
                self.current_user
            )

        else:

            messagebox.showerror(
                "Access Error",
                "Invalid user role."
            )

            self.logout()

    def logout(self):

        # Clear user information
        self.current_user = None
        self.selected_role = None

        # Return to the role selection screen
        self.show_welcome()
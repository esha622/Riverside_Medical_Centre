
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from pages import admin, doctor, receptionist, patient

BG = "#F3F6FB"
WHITE = "#FFFFFF"
NAVY = "#111B30"
NAVY_LIGHT = "#1D2B43"
BLUE = "#3478F6"
TEAL = "#0D9488"
TEXT = "#17243B"
MUTED = "#738198"
BORDER = "#E1E8F0"

ROUTES = {
    "Administrator": (admin.SECTIONS, admin.show_admin),
    "Doctor": (doctor.SECTIONS, doctor.show_doctor),
    "Receptionist": (
        receptionist.SECTIONS,
        receptionist.show_receptionist
    ),
    "Patient": (patient.SECTIONS, patient.show_patient)
}


class RiversideGUI:

    def __init__(self, root, logic):
        self.root = root
        self.logic = logic
        self.user = None
        self.current_page = "Overview"

        self.root.title("Riverside Medical Centre")
        self.root.geometry("1350x850")
        self.root.minsize(1000, 680)
        self.root.configure(bg=BG)

        self.configure_styles()
        self.login_screen()

    def configure_styles(self):
        style = ttk.Style()

        style.configure(
            "Treeview",
            rowheight=38,
            font=("Helvetica", 10),
            background=WHITE,
            fieldbackground=WHITE,
            foreground=TEXT,
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            font=("Helvetica", 10, "bold"),
            padding=12
        )

        style.map(
            "Treeview",
            background=[("selected", "#DDEAFE")],
            foreground=[("selected", NAVY)]
        )

        style.configure(
            "Riverside.TCombobox",
            padding=8,
            font=("Helvetica", 11)
        )

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def label(
        self, parent, text, size=11,
        color=TEXT, bold=False, background=WHITE
    ):
        return tk.Label(
            parent,
            text=text,
            bg=background,
            fg=color,
            font=(
                "Helvetica",
                size,
                "bold" if bold else "normal"
            ),
            anchor="w"
        )

    # ==========================================
    # WELCOME / LOGIN SCREEN
    # ==========================================

    def login_screen(self):
        self.user = None
        self.clear()

        outer = tk.Frame(self.root, bg=BG)
        outer.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=35
        )

        container = tk.Frame(
            outer,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        container.pack(fill="both", expand=True)

        # LEFT BRANDING AREA
        left = tk.Frame(
            container,
            bg=NAVY,
            width=450
        )
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        brand = tk.Frame(left, bg=NAVY)
        brand.pack(
            anchor="w",
            padx=45,
            pady=(48, 0)
        )

        self.label(
            brand,
            "✚  RIVERSIDE",
            24,
            WHITE,
            True,
            NAVY
        ).pack(anchor="w")

        self.label(
            brand,
            "MEDICAL CENTRE",
            11,
            "#83D8D0",
            True,
            NAVY
        ).pack(
            anchor="w",
            padx=47,
            pady=(5, 0)
        )

        welcome = tk.Frame(left, bg=NAVY)
        welcome.pack(
            fill="x",
            padx=45,
            pady=(115, 0)
        )

        tk.Label(
            welcome,
            text="Better care.\nBetter connected.",
            font=("Helvetica", 30, "bold"),
            fg=WHITE,
            bg=NAVY,
            justify="left",
            anchor="w"
        ).pack(anchor="w")

        tk.Label(
            welcome,
            text=(
                "A simpler way to manage care,\n"
                "appointments and patient information."
            ),
            font=("Helvetica", 12),
            fg="#AFBED1",
            bg=NAVY,
            justify="left",
            anchor="w"
        ).pack(anchor="w", pady=(22, 0))

        # Simple visual decoration
        accent = tk.Frame(
            welcome,
            bg=TEAL,
            height=5,
            width=75
        )
        accent.pack(
            anchor="w",
            pady=(35, 0)
        )
        accent.pack_propagate(False)

        self.label(
            left,
            "RIVERSIDE  /  HEALTHCARE PORTAL",
            9,
            "#9EB2C8",
            True,
            NAVY
        ).pack(
            side="bottom",
            anchor="w",
            padx=45,
            pady=38
        )

        # RIGHT LOGIN AREA
        right = tk.Frame(container, bg=WHITE)
        right.pack(
            side="left",
            fill="both",
            expand=True
        )

        form = tk.Frame(right, bg=WHITE)
        form.place(
            relx=0.5,
            rely=0.49,
            anchor="center",
            relwidth=0.72
        )

        self.label(
            form,
            "Welcome back",
            29,
            NAVY,
            True
        ).pack(anchor="w")

        self.label(
            form,
            "Please sign in to continue.",
            12,
            MUTED
        ).pack(
            anchor="w",
            pady=(10, 38)
        )

        # Username
        self.label(
            form,
            "Username",
            11,
            TEXT,
            True
        ).pack(anchor="w", pady=(0, 8))

        username = tk.Entry(
            form,
            font=("Helvetica", 12),
            bg="#F8FAFD",
            fg=TEXT,
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=BLUE,
            insertbackground=TEXT
        )
        username.pack(
            fill="x",
            ipady=14
        )

        # Password
        self.label(
            form,
            "Password",
            11,
            TEXT,
            True
        ).pack(
            anchor="w",
            pady=(25, 8)
        )

        password_frame = tk.Frame(
            form,
            bg="#F8FAFD",
            highlightbackground=BORDER,
            highlightthickness=1
        )
        password_frame.pack(fill="x")

        password = tk.Entry(
            password_frame,
            show="•",
            font=("Helvetica", 12),
            bg="#F8FAFD",
            fg=TEXT,
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            insertbackground=TEXT
        )

        password.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(14, 6),
            ipady=14
        )

        visible = tk.BooleanVar(value=False)

        def toggle_password():
            visible.set(not visible.get())
            password.configure(
                show="" if visible.get() else "•"
            )
            show_button.configure(
                text="Hide" if visible.get() else "Show"
            )

        show_button = tk.Label(
            password_frame,
            text="Show",
            bg="#F8FAFD",
            fg=BLUE,
            cursor="hand2",
            font=("Helvetica", 10, "bold"),
            padx=14
        )
        show_button.pack(side="right")
        show_button.bind(
            "<Button-1>",
            lambda event: toggle_password()
        )

        error_text = tk.StringVar(value="")

        tk.Label(
            form,
            textvariable=error_text,
            bg=WHITE,
            fg="#DC2626",
            font=("Helvetica", 10),
            anchor="w"
        ).pack(
            fill="x",
            pady=(13, 0)
        )

        def sign_in(event=None):
            entered_username = username.get().strip()
            entered_password = password.get()

            if not entered_username or not entered_password:
                error_text.set(
                    "Please enter your username and password."
                )
                return

            try:
                account = self.logic.login(
                    entered_username,
                    entered_password
                )

                if account["role"] not in ROUTES:
                    raise ValueError("Unsupported role.")

                self.user = account
                self.current_page = "Overview"
                self.dashboard()

            except (ValueError, PermissionError):
                error_text.set(
                    "Invalid username or password."
                )

        # Canvas-based button for consistent macOS styling
        login_button = tk.Canvas(
            form,
            height=54,
            bg=WHITE,
            highlightthickness=0,
            cursor="hand2"
        )
        login_button.pack(
            fill="x",
            pady=(24, 0)
        )

        def draw_login_button(color):
            login_button.delete("all")
            width = max(
                login_button.winfo_width(), 100
            )

            login_button.create_rectangle(
                0, 0, width, 54,
                fill=color,
                outline=color
            )

            login_button.create_text(
                width / 2,
                27,
                text="Sign In   →",
                fill=WHITE,
                font=("Helvetica", 13, "bold")
            )

        login_button.bind(
            "<Configure>",
            lambda event: draw_login_button(BLUE)
        )
        login_button.bind(
            "<Enter>",
            lambda event: draw_login_button("#245ED6")
        )
        login_button.bind(
            "<Leave>",
            lambda event: draw_login_button(BLUE)
        )
        login_button.bind(
            "<Button-1>",
            sign_in
        )

        username.bind("<Return>", sign_in)
        password.bind("<Return>", sign_in)

        self.label(
            form,
            "Authorised access only",
            10,
            MUTED
        ).pack(pady=(27, 0))

        username.focus_set()

    # ==========================================
    # ROLE-BASED DASHBOARD
    # ==========================================

    def dashboard(self):
        if not self.user:
            self.login_screen()
            return

        self.clear()

        sections, renderer = ROUTES[self.user["role"]]

        if self.current_page not in sections:
            self.current_page = sections[0]

        # Sidebar
        sidebar = tk.Frame(
            self.root,
            bg=NAVY,
            width=255
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        self.label(
            sidebar,
            "✚  RIVERSIDE",
            19,
            WHITE,
            True,
            NAVY
        ).pack(
            anchor="w",
            padx=24,
            pady=(35, 6)
        )

        self.label(
            sidebar,
            "MEDICAL CENTRE",
            9,
            "#83D8D0",
            True,
            NAVY
        ).pack(
            anchor="w",
            padx=60
        )

        self.label(
            sidebar,
            self.user["role"].upper(),
            10,
            "#91A7BE",
            True,
            NAVY
        ).pack(
            anchor="w",
            padx=24,
            pady=(48, 18)
        )

        icons = {
            "Overview": "▦",
            "Patients": "♙",
            "Appointments": "▤",
            "My Appointments": "▤",
            "Manage Appointments": "▤",
            "Book Appointment": "+",
            "Doctor Schedule": "◷",
            "Consultations": "✚",
            "My Records": "▣",
            "Staff": "♙",
            "Services": "◇",
            "Reports": "▥",
            "Accounts": "⚙"
        }

        for section in sections:
            selected = section == self.current_page

            nav = tk.Label(
                sidebar,
                text=(
                    f"  {icons.get(section, '•')}   "
                    f"{section}"
                ),
                bg=BLUE if selected else NAVY,
                fg=WHITE if selected else "#C0CDDE",
                font=(
                    "Helvetica",
                    11,
                    "bold" if selected else "normal"
                ),
                anchor="w",
                cursor="hand2",
                pady=14
            )
            nav.pack(
                fill="x",
                padx=14,
                pady=3
            )

            nav.bind(
                "<Button-1>",
                lambda event, page=section:
                    self.open_page(page)
            )

        # User and logout area
        logout_area = tk.Frame(
            sidebar,
            bg=NAVY
        )
        logout_area.pack(
            side="bottom",
            fill="x",
            padx=16,
            pady=24
        )

        self.label(
            logout_area,
            self.user["name"],
            10,
            WHITE,
            True,
            NAVY
        ).pack(
            anchor="w",
            padx=8,
            pady=(0, 14)
        )

        logout = tk.Label(
            logout_area,
            text="↪   Sign Out",
            bg=NAVY_LIGHT,
            fg=WHITE,
            font=("Helvetica", 11, "bold"),
            cursor="hand2",
            pady=13
        )
        logout.pack(fill="x")
        logout.bind(
            "<Button-1>",
            lambda event: self.login_screen()
        )

        # Main content area
        main = tk.Frame(
            self.root,
            bg=BG
        )
        main.pack(
            side="left",
            fill="both",
            expand=True
        )

        header = tk.Frame(
            main,
            bg=WHITE,
            height=78
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        self.label(
            header,
            self.current_page,
            17,
            NAVY,
            True
        ).pack(
            side="left",
            padx=32,
            pady=23
        )

        self.label(
            header,
            datetime.now().strftime("%d %B %Y")
            + "    •    " + self.user["name"],
            10,
            MUTED
        ).pack(
            side="right",
            padx=32
        )

        # Scrollable dashboard
        canvas = tk.Canvas(
            main,
            bg=BG,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            main,
            orient="vertical",
            command=canvas.yview
        )
        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )
        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        content = tk.Frame(
            canvas,
            bg=BG
        )

        window = canvas.create_window(
            (30, 28),
            window=content,
            anchor="nw"
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                window,
                width=max(450, event.width - 60)
            )
        )

        content.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        try:
            renderer(
                content,
                self.user,
                self.logic,
                self.current_page,
                self.dashboard
            )
        except Exception as error:
            messagebox.showerror(
                "Dashboard Error",
                str(error)
            )

    def open_page(self, page):
        self.current_page = page
        self.dashboard()
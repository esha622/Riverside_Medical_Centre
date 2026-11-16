import tkinter as tk
from tkinter import ttk, messagebox

class RiversideGUI:
    def __init__(self, root, logic):
        self.root = root
        self.logic = logic
        self.current_role = "Admin"

        # Window setup
        self.root.title("Riverside Medical Centre - Management System")
        self.root.geometry("1050x620")
        self.root.configure(bg="#f4f6f9")

        # Style setup for professional tables (Treeview)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="white", foreground="#333333", rowheight=28, fieldbackground="white", font=("Arial", 10))
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", font=("Arial", 10, "bold"))

        # --- 1. LEFT DARK SIDEBAR ---
        self.sidebar = tk.Frame(self.root, bg="#1e293b", width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False) # Keep sidebar width fixed

        # Logo / Clinic Title
        tk.Label(self.sidebar, text="✚ RIVERSIDE", bg="#1e293b", fg="#38bdf8", font=("Arial", 16, "bold")).pack(pady=(25, 5))
        tk.Label(self.sidebar, text="Medical Centre", bg="#1e293b", fg="#94a3b8", font=("Arial", 10)).pack(pady=(0, 25))

        # Sidebar Navigation Buttons
        self.create_nav_button("📊  Dashboard", self.show_dashboard)
        self.create_nav_button("👤  Patient Registration", self.show_patients)
        self.create_nav_button("📅  Appointments", self.show_appointments)
        self.create_nav_button("🩺  Doctor Workload", self.show_reports)

        # Bottom Role Switcher in Sidebar
        self.role_label = tk.Label(self.sidebar, text=f"Role: {self.current_role}", bg="#1e293b", fg="#fbbf24", font=("Arial", 10, "bold"))
        self.role_label.pack(side="bottom", pady=(5, 20))

        tk.Button(self.sidebar, text="Switch Role", bg="#334155", fg="white", relief="flat", command=self.toggle_role).pack(side="bottom", fill="x", padx=20, pady=5)

        # --- 2. RIGHT MAIN AREA (Top Header + White Content Area) ---
        self.right_side = tk.Frame(self.root, bg="#f4f6f9")
        self.right_side.pack(side="right", expand=True, fill="both")

        # Top White Header Bar
        self.header = tk.Frame(self.right_side, bg="white", height=55)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.page_title = tk.Label(self.header, text="Dashboard Overview", bg="white", fg="#1e293b", font=("Arial", 14, "bold"))
        self.page_title.pack(side="left", padx=20, pady=12)

        tk.Label(self.header, text="WELCOME ADMIN", bg="white", fg="#64748b", font=("Arial", 9, "bold")).pack(side="right", padx=20)

        # Main Dynamic Content Frame
        self.content = tk.Frame(self.right_side, bg="#f4f6f9")
        self.content.pack(expand=True, fill="both", padx=20, pady=20)

        # Start on the Dashboard screen
        self.show_dashboard()

    def create_nav_button(self, text, command):
        btn = tk.Button(
            self.sidebar, text=text, bg="#1e293b", fg="white",
            font=("Arial", 11), anchor="w", padx=20, pady=12,
            relief="flat", activebackground="#0f172a", activeforeground="#38bdf8",
            command=command
        )
        btn.pack(fill="x")

    def clear_content(self):
        # Removes old widgets before drawing a new page
        for widget in self.content.winfo_children():
            widget.destroy()

    def toggle_role(self):
        if self.current_role == "Admin":
            self.current_role = "Receptionist"
        else:
            self.current_role = "Admin"
        self.role_label.config(text=f"Role: {self.current_role}")
        messagebox.showinfo("Role Changed", f"Switched user role to: {self.current_role}")

    # =========================================================================
    # PAGE 1: DASHBOARD (KPI Summary Cards + Upcoming Appointments Table)
    # =========================================================================
    def show_dashboard(self):
        self.clear_content()
        self.page_title.config(text="Dashboard Overview")

        # Get counts from database via Business Logic -> Data Access Layer
        total_patients = len(self.logic.dal.get_all_patients())
        total_doctors = len(self.logic.dal.get_all_staff())
        total_appts = len(self.logic.dal.get_full_appointment_list())

        # Row of 3 Summary Cards
        cards_frame = tk.Frame(self.content, bg="#f4f6f9")
        cards_frame.pack(fill="x", pady=(0, 20))

        self.create_kpi_card(cards_frame, "Total Patients", str(total_patients), "#3b82f6", 0)
        self.create_kpi_card(cards_frame, "Active Doctors", str(total_doctors), "#10b981", 1)
        self.create_kpi_card(cards_frame, "Scheduled Appointments", str(total_appts), "#8b5cf6", 2)

        # Table Section below cards
        table_card = tk.Frame(self.content, bg="white", padx=15, pady=15)
        table_card.pack(expand=True, fill="both")

        tk.Label(table_card, text="Recent Appointments Schedule", bg="white", fg="#1e293b", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 10))

        columns = ("ID", "Patient", "Doctor", "Service", "Date & Time", "Status")
        tree = ttk.Treeview(table_card, columns=columns, show="headings", height=10)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        for row in self.logic.dal.get_full_appointment_list():
            tree.insert("", tk.END, values=(row[0], f"{row[1]} {row[2]}", f"Dr. {row[3]}", row[4], row[5], row[6]))

        tree.pack(expand=True, fill="both")

    def create_kpi_card(self, parent, title, count, accent_color, col_index):
        card = tk.Frame(parent, bg="white", padx=20, pady=15)
        card.grid(row=0, column=col_index, padx=10, sticky="ew")
        parent.grid_columnconfigure(col_index, weight=1)

        # Colored top bar on card
        tk.Frame(card, bg=accent_color, height=4).pack(fill="x", pady=(0, 10))
        tk.Label(card, text=title, bg="white", fg="#64748b", font=("Arial", 10)).pack(anchor="w")
        tk.Label(card, text=count, bg="white", fg="#1e293b", font=("Arial", 22, "bold")).pack(anchor="w", pady=(5, 0))

    # =========================================================================
    # PAGE 2: PATIENT REGISTRATION & DIRECTORY
    # =========================================================================
    def show_patients(self):
        self.clear_content()
        self.page_title.config(text="Patient Registration & Records")

        # White Form Card
        form_card = tk.Frame(self.content, bg="white", padx=20, pady=15)
        form_card.pack(fill="x", pady=(0, 15))

        tk.Label(form_card, text="New Patient Registration Form", bg="white", fg="#0284c7", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        # Left Column Inputs
        tk.Label(form_card, text="First Name *", bg="white").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_fname = tk.Entry(form_card, width=25, bg="#f8fafc")
        self.entry_fname.grid(row=1, column=1, padx=15, pady=5)

        tk.Label(form_card, text="DOB (YYYY-MM-DD) *", bg="white").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_dob = tk.Entry(form_card, width=25, bg="#f8fafc")
        self.entry_dob.grid(row=2, column=1, padx=15, pady=5)

        tk.Label(form_card, text="Email Address *", bg="white").grid(row=3, column=0, sticky="w", pady=5)
        self.entry_email = tk.Entry(form_card, width=25, bg="#f8fafc")
        self.entry_email.grid(row=3, column=1, padx=15, pady=5)

        # Right Column Inputs
        tk.Label(form_card, text="Last Name *", bg="white").grid(row=1, column=2, sticky="w", pady=5)
        self.entry_lname = tk.Entry(form_card, width=25, bg="#f8fafc")
        self.entry_lname.grid(row=1, column=3, padx=15, pady=5)

        tk.Label(form_card, text="Mobile Phone *", bg="white").grid(row=2, column=2, sticky="w", pady=5)
        self.entry_phone = tk.Entry(form_card, width=25, bg="#f8fafc")
        self.entry_phone.grid(row=2, column=3, padx=15, pady=5)

        # Action Buttons
        btn_frame = tk.Frame(form_card, bg="white")
        btn_frame.grid(row=4, column=0, columnspan=4, sticky="w", pady=(15, 5))

        tk.Button(btn_frame, text="Save Patient", bg="#10b981", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5, relief="flat", command=self.save_patient).pack(side="left", padx=(0, 10))
        tk.Button(btn_frame, text="Load Patient Directory", bg="#3b82f6", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5, relief="flat", command=self.load_patient_table).pack(side="left")

        # Patient Table Card
        table_card = tk.Frame(self.content, bg="white", padx=15, pady=15)
        table_card.pack(expand=True, fill="both")

        columns = ("ID", "First Name", "Last Name", "DOB", "Phone", "Email")
        self.patient_tree = ttk.Treeview(table_card, columns=columns, show="headings", height=8)
        for col in columns:
            self.patient_tree.heading(col, text=col)
            self.patient_tree.column(col, width=115)
        self.patient_tree.pack(expand=True, fill="both")

    def save_patient(self):
        success, msg = self.logic.register_patient(
            self.entry_fname.get(),
            self.entry_lname.get(),
            self.entry_dob.get(),
            self.entry_phone.get(),
            self.entry_email.get()
        )
        if success:
            messagebox.showinfo("Saved", msg)
            self.load_patient_table()
        else:
            messagebox.showerror("Input Error", msg)

    def load_patient_table(self):
        # Clear existing rows
        for row in self.patient_tree.get_children():
            self.patient_tree.delete(row)

        # Check security role via Business Logic Layer
        success, data = self.logic.fetch_patients_securely(self.current_role)
        if not success:
            messagebox.showwarning("Access Restricted", data)
            return

        for p in data:
            self.patient_tree.insert("", tk.END, values=(p.patient_id, p.first_name, p.last_name, p.dob, p.phone, p.email))

    # =========================================================================
    # PAGE 3: APPOINTMENTS BOOKING & SCHEDULE
    # =========================================================================
    def show_appointments(self):
        self.clear_content()
        self.page_title.config(text="Appointment Booking System")

        form_card = tk.Frame(self.content, bg="white", padx=20, pady=15)
        form_card.pack(fill="x", pady=(0, 15))

        tk.Label(form_card, text="Schedule New Appointment", bg="white", fg="#0284c7", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        tk.Label(form_card, text="Patient ID:", bg="white").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_pid = tk.Entry(form_card, width=20, bg="#f8fafc")
        self.entry_pid.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(form_card, text="Doctor ID (1 or 2):", bg="white").grid(row=1, column=2, sticky="w", pady=5)
        self.entry_sid = tk.Entry(form_card, width=20, bg="#f8fafc")
        self.entry_sid.grid(row=1, column=3, padx=10, pady=5)

        tk.Label(form_card, text="Service ID (1 or 2):", bg="white").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_srvid = tk.Entry(form_card, width=20, bg="#f8fafc")
        self.entry_srvid.grid(row=2, column=1, padx=10, pady=5)

        tk.Label(form_card, text="Date & Time (YYYY-MM-DD HH:MM):", bg="white").grid(row=2, column=2, sticky="w", pady=5)
        self.entry_dt = tk.Entry(form_card, width=20, bg="#f8fafc")
        self.entry_dt.grid(row=2, column=3, padx=10, pady=5)

        tk.Button(form_card, text="Confirm Booking", bg="#10b981", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5, relief="flat", command=self.book_appt).grid(row=3, column=0, columnspan=2, sticky="w", pady=10)

        # Table Card
        table_card = tk.Frame(self.content, bg="white", padx=15, pady=15)
        table_card.pack(expand=True, fill="both")

        columns = ("Appt ID", "Patient Name", "Doctor", "Service", "Date & Time", "Status")
        self.appt_tree = ttk.Treeview(table_card, columns=columns, show="headings", height=9)
        for col in columns:
            self.appt_tree.heading(col, text=col)
            self.appt_tree.column(col, width=120)
        self.appt_tree.pack(expand=True, fill="both")
        self.refresh_appt_table()

    def book_appt(self):
        try:
            pid = int(self.entry_pid.get())
            sid = int(self.entry_sid.get())
            srvid = int(self.entry_srvid.get())
        except ValueError:
            messagebox.showerror("Error", "Patient ID, Doctor ID, and Service ID must be numbers.")
            return

        success, msg = self.logic.schedule_appointment(pid, sid, srvid, self.entry_dt.get())
        if success:
            messagebox.showinfo("Confirmed", msg)
            self.refresh_appt_table()
        else:
            messagebox.showerror("Booking Error", msg)

    def refresh_appt_table(self):
        for row in self.appt_tree.get_children():
            self.appt_tree.delete(row)
        for r in self.logic.dal.get_full_appointment_list():
            self.appt_tree.insert("", tk.END, values=(r[0], f"{r[1]} {r[2]}", f"Dr. {r[3]}", r[4], r[5], r[6]))

    # =========================================================================
    # PAGE 4: STAFF & ANALYTICS REPORT
    # =========================================================================
    def show_reports(self):
        self.clear_content()
        self.page_title.config(text="Staff Directory & Workload Analytics")

        table_card = tk.Frame(self.content, bg="white", padx=20, pady=20)
        table_card.pack(expand=True, fill="both")

        tk.Label(table_card, text="Doctor Workload Summary (SQL GROUP BY & COUNT Report)", bg="white", fg="#1e293b", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 15))

        columns = ("Doctor Last Name", "Department / Specialism", "Total Assigned Appointments")
        tree = ttk.Treeview(table_card, columns=columns, show="headings", height=10)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=220)

        for r in self.logic.dal.get_appointments_per_doctor():
            tree.insert("", tk.END, values=(f"Dr. {r[0]}", r[1], r[2]))

        tree.pack(expand=True, fill="both")
import tkinter as tk
from tkinter import ttk, messagebox

class RiversideGUI:
    def __init__(self, root, logic):
        self.root = root
        self.logic = logic
        self.current_role = "Admin"  # Default role

        self.root.title("Riverside Medical Centre - Admin System")
        self.root.geometry("750x500")

        # Top Bar for Role Switching (Demonstrates Security/Privacy)
        top_frame = tk.Frame(self.root, bg="#2c3e50", pady=10)
        top_frame.pack(fill="x")

        tk.Label(top_frame, text="Riverside Medical Centre", fg="white", bg="#2c3e50", font=("Arial", 14, "bold")).pack(side="left", padx=15)
        
        self.role_label = tk.Label(top_frame, text=f"Logged in as: {self.current_role}", fg="#f1c40f", bg="#2c3e50", font=("Arial", 10, "bold"))
        self.role_label.pack(side="right", padx=15)

        tk.Button(top_frame, text="Switch Role (Admin/Receptionist)", command=self.toggle_role).pack(side="right", padx=5)

        # Create Tabs
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(expand=1, fill="both", padx=10, pady=10)

        self.tab_patients = tk.Frame(self.tabs)
        self.tab_appointments = tk.Frame(self.tabs)
        self.tab_reports = tk.Frame(self.tabs)

        self.tabs.add(self.tab_patients, text="1. Patients")
        self.tabs.add(self.tab_appointments, text="2. Appointments")
        self.tabs.add(self.tab_reports, text="3. Staff Reports")

        self.setup_patients_tab()
        self.setup_appointments_tab()
        self.setup_reports_tab()

    def toggle_role(self):
        if self.current_role == "Admin":
            self.current_role = "Receptionist"
        else:
            self.current_role = "Admin"
        self.role_label.config(text=f"Logged in as: {self.current_role}")
        messagebox.showinfo("Role Switched", f"You are now acting as: {self.current_role}")

    # --- TAB 1: PATIENTS ---
    def setup_patients_tab(self):
        form_frame = tk.LabelFrame(self.tab_patients, text="Register New Patient", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(form_frame, text="First Name:").grid(row=0, column=0, sticky="w")
        self.entry_fname = tk.Entry(form_frame)
        self.entry_fname.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(form_frame, text="Last Name:").grid(row=0, column=2, sticky="w")
        self.entry_lname = tk.Entry(form_frame)
        self.entry_lname.grid(row=0, column=3, padx=5, pady=2)

        tk.Label(form_frame, text="DOB (YYYY-MM-DD):").grid(row=1, column=0, sticky="w")
        self.entry_dob = tk.Entry(form_frame)
        self.entry_dob.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(form_frame, text="Phone:").grid(row=1, column=2, sticky="w")
        self.entry_phone = tk.Entry(form_frame)
        self.entry_phone.grid(row=1, column=3, padx=5, pady=2)

        tk.Label(form_frame, text="Email:").grid(row=2, column=0, sticky="w")
        self.entry_email = tk.Entry(form_frame)
        self.entry_email.grid(row=2, column=1, padx=5, pady=2)

        tk.Button(form_frame, text="Save Patient", bg="#27ae60", fg="white", command=self.save_patient_click).grid(row=2, column=3, pady=5)

        # Patient Display Box
        tk.Button(self.tab_patients, text="Load All Patients", command=self.load_patients_click).pack(pady=5)
        self.patient_listbox = tk.Listbox(self.tab_patients, width=90, height=12)
        self.patient_listbox.pack(padx=10, pady=5)

    def save_patient_click(self):
        success, msg = self.logic.register_patient(
            self.entry_fname.get(),
            self.entry_lname.get(),
            self.entry_dob.get(),
            self.entry_phone.get(),
            self.entry_email.get()
        )
        if success:
            messagebox.showinfo("Success", msg)
            self.load_patients_click()
        else:
            messagebox.showerror("Validation Error", msg)

    def load_patients_click(self):
        self.patient_listbox.delete(0, tk.END)
        success, data = self.logic.fetch_patients_securely(self.current_role)
        if not success:
            messagebox.showwarning("Security Alert", data)
            return
        for p in data:
            self.patient_listbox.insert(tk.END, f"ID: {p.patient_id} | {p.first_name} {p.last_name} | DOB: {p.dob} | Phone: {p.phone}")

    # --- TAB 2: APPOINTMENTS ---
    def setup_appointments_tab(self):
        form_frame = tk.LabelFrame(self.tab_appointments, text="Book Appointment", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(form_frame, text="Patient ID:").grid(row=0, column=0)
        self.entry_pid = tk.Entry(form_frame, width=10)
        self.entry_pid.grid(row=0, column=1, padx=5)

        tk.Label(form_frame, text="Staff ID (1 or 2):").grid(row=0, column=2)
        self.entry_sid = tk.Entry(form_frame, width=10)
        self.entry_sid.grid(row=0, column=3, padx=5)

        tk.Label(form_frame, text="Service ID (1 or 2):").grid(row=1, column=0)
        self.entry_srvid = tk.Entry(form_frame, width=10)
        self.entry_srvid.grid(row=1, column=1, padx=5)

        tk.Label(form_frame, text="Date/Time (YYYY-MM-DD HH:MM):").grid(row=1, column=2)
        self.entry_dt = tk.Entry(form_frame, width=18)
        self.entry_dt.grid(row=1, column=3, padx=5)

        tk.Button(form_frame, text="Book Appointment", bg="#2980b9", fg="white", command=self.book_appt_click).grid(row=2, column=3, pady=5)

        tk.Button(self.tab_appointments, text="Refresh Appointments (JOIN Query)", command=self.load_appts_click).pack(pady=5)
        self.appt_listbox = tk.Listbox(self.tab_appointments, width=95, height=12)
        self.appt_listbox.pack(padx=10, pady=5)

    def book_appt_click(self):
        try:
            pid = int(self.entry_pid.get())
            sid = int(self.entry_sid.get())
            srvid = int(self.entry_srvid.get())
        except ValueError:
            messagebox.showerror("Input Error", "IDs must be numbers.")
            return

        success, msg = self.logic.schedule_appointment(pid, sid, srvid, self.entry_dt.get())
        if success:
            messagebox.showinfo("Booked", msg)
            self.load_appts_click()
        else:
            messagebox.showerror("Booking Error", msg)

    def load_appts_click(self):
        self.appt_listbox.delete(0, tk.END)
        rows = self.logic.dal.get_full_appointment_list()
        for r in rows:
            self.appt_listbox.insert(tk.END, f"Appt #{r[0]} | Patient: {r[1]} {r[2]} | Dr. {r[3]} | {r[4]} | {r[5]} [{r[6]}]")

    # --- TAB 3: REPORTS ---
    def setup_reports_tab(self):
        tk.Button(self.tab_reports, text="Generate Doctor Workload Report (GROUP BY Query)", command=self.load_report_click).pack(pady=15)
        self.report_listbox = tk.Listbox(self.tab_reports, width=80, height=12)
        self.report_listbox.pack(padx=10, pady=10)

    def load_report_click(self):
        self.report_listbox.delete(0, tk.END)
        rows = self.logic.dal.get_appointments_per_doctor()
        for r in rows:
            self.report_listbox.insert(tk.END, f"Dr. {r[0]} ({r[1]}) — Total Appointments: {r[2]}")
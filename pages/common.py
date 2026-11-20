import tkinter as tk
from tkinter import ttk, messagebox

BG = "#F3F7FB"
NAVY = "#142D45"
TEAL = "#0D9488"
WHITE = "#FFFFFF"
TEXT = "#23364D"
MUTED = "#718096"
BORDER = "#E1E8EF"


def title(parent, heading, subtitle=""):
    tk.Label(
        parent, text=heading, bg=BG, fg=NAVY,
        font=("Helvetica", 23, "bold")
    ).pack(anchor="w", pady=(0, 4))

    if subtitle:
        tk.Label(
            parent, text=subtitle, bg=BG, fg=MUTED,
            font=("Helvetica", 11)
        ).pack(anchor="w", pady=(0, 20))


def panel(parent, heading):
    frame = tk.Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    frame.pack(fill="x", pady=(0, 16))

    tk.Label(
        frame, text=heading, bg=WHITE, fg=NAVY,
        font=("Helvetica", 13, "bold")
    ).pack(anchor="w", padx=18, pady=(16, 8))

    body = tk.Frame(frame, bg=WHITE)
    body.pack(fill="both", expand=True, padx=18, pady=(0, 16))
    return body


def field(parent, label, value=""):
    tk.Label(
        parent, text=label, bg=WHITE, fg=MUTED,
        font=("Helvetica", 10)
    ).pack(anchor="w", pady=(9, 4))

    entry = ttk.Entry(parent, width=40)
    entry.pack(fill="x", ipady=5)

    if value:
        entry.insert(0, str(value))

    return entry

def dropdown(parent, label, choices):
    tk.Label(
        parent,
        text=label,
        bg=WHITE,
        fg=TEXT,
        font=("Helvetica", 10, "bold")
    ).pack(anchor="w", pady=(14, 6))

    mapping = {
        f"{name} · ID {identifier}": identifier
        for identifier, name in choices
    }

    combo = ttk.Combobox(
        parent,
        state="readonly",
        values=list(mapping.keys()),
        style="Riverside.TCombobox",
        height=12
    )

    combo.pack(fill="x", ipady=5)
    combo.set("")

    return combo, mapping


def action(parent, label, command, primary=True):
    return tk.Button(
        parent, text=label, command=command,
        bg=TEAL if primary else "#E7EFF5",
        fg=WHITE if primary else NAVY,
        activebackground="#0F766E",
        activeforeground=WHITE,
        relief="flat", cursor="hand2",
        padx=18, pady=10,
        font=("Helvetica", 10, "bold")
    )


def grid_table(parent, columns, rows, height=9):
    wrapper = tk.Frame(parent, bg=WHITE)
    wrapper.pack(fill="both", expand=True, pady=6)

    tree = ttk.Treeview(
        wrapper, columns=columns,
        show="headings", height=height
    )

    for column in columns:
        tree.heading(column, text=column)
        tree.column(
            column, width=135, minwidth=90, stretch=True
        )

    for row in rows:
        tree.insert("", "end", values=row)

    scroll = ttk.Scrollbar(
        wrapper, orient="vertical", command=tree.yview
    )
    tree.configure(yscrollcommand=scroll.set)

    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    return tree


def chosen(tree):
    selected = tree.selection()
    if not selected:
        raise ValueError("Please select a row.")
    return tree.item(selected[0], "values")


def execute(operation, refresh):
    try:
        operation()
        messagebox.showinfo("Success", "Changes saved successfully.")
        refresh()
    except (ValueError, PermissionError) as error:
        messagebox.showwarning("Unable to continue", str(error))
    except Exception as error:
        messagebox.showerror(
            "Application error",
            f"{type(error).__name__}: {error}"
        )


def cards(parent, items):
    container = tk.Frame(parent, bg=BG)
    container.pack(fill="x", pady=(0, 20))

    for label, value in items:
        card = tk.Frame(
            container, bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        card.pack(
            side="left", expand=True, fill="x",
            padx=(0, 10)
        )

        tk.Label(
            card, text=label.upper(),
            bg=WHITE, fg=MUTED,
            font=("Helvetica", 9, "bold")
        ).pack(anchor="w", padx=16, pady=(16, 5))

        tk.Label(
            card, text=str(value), bg=WHITE, fg=NAVY,
            font=("Helvetica", 25, "bold")
        ).pack(anchor="w", padx=16, pady=(0, 17))


def appointment_table(parent, rows):
    return grid_table(
        parent,
        ("ID", "Patient", "Doctor",
         "Service", "Date / Time", "Status"),
        rows
    )


def patient_page(parent, user, logic, refresh, can_delete=False):
    body = panel(parent, "Patient Directory")

    search = field(body, "Search by name, email or phone")

    results = tk.Frame(body, bg=WHITE)
    results.pack(fill="both", expand=True)

    form = panel(parent, "Register or Edit Patient")

    name = field(form, "Full name")
    dob = field(form, "Date of birth (YYYY-MM-DD)")
    phone = field(form, "Phone number")
    email = field(form, "Email address")

    state = {"id": None}

    def load():
        for widget in results.winfo_children():
            widget.destroy()

        tree = grid_table(
            results,
            ("ID", "Name", "DOB", "Phone",
             "Email", "Registered"),
            logic.patients(user, search.get())
        )

        def select_row(event):
            try:
                row = chosen(tree)
                state["id"] = int(row[0])

                for entry, value in zip(
                    (name, dob, phone, email), row[1:5]
                ):
                    entry.delete(0, "end")
                    entry.insert(0, value)
            except ValueError:
                pass

        tree.bind("<<TreeviewSelect>>", select_row)

    action(
        body, "Search Patients", load, False
    ).pack(anchor="w", pady=10)

    load()

    buttons = tk.Frame(form, bg=WHITE)
    buttons.pack(anchor="w", pady=14)

    action(
        buttons, "Register Patient",
        lambda: execute(
            lambda: logic.create_patient(
                user, name.get(), dob.get(),
                phone.get(), email.get()
            ), refresh
        )
    ).pack(side="left", padx=(0, 8))

    def update():
        if state["id"] is None:
            raise ValueError("Select a patient to update.")

        logic.update_patient(
            user, state["id"],
            name.get(), dob.get(),
            phone.get(), email.get()
        )

    action(
        buttons, "Update Selected",
        lambda: execute(update, refresh), False
    ).pack(side="left", padx=(0, 8))

    if can_delete:
        def delete():
            if state["id"] is None:
                raise ValueError("Select a patient.")

            if messagebox.askyesno(
                "Confirm deletion",
                "Delete this patient record?"
            ):
                logic.delete_patient(user, state["id"])

        action(
            buttons, "Delete Selected",
            lambda: execute(delete, refresh), False
        ).pack(side="left")


def booking_page(parent, user, logic, refresh, choose_patient):
    body = panel(parent, "Book a New Appointment")

    patient_box = None
    patient_map = {}

    if choose_patient:
        patient_box, patient_map = dropdown(
            body,
            "Patient",
            [
                (p[0], p[1])
                for p in logic.patients(user)
            ]
        )

    doctor_box, doctor_map = dropdown(
        body,
        "Doctor",
        logic.doctors(user)
    )

    service_box, service_map = dropdown(
        body,
        "Service",
        [
            (s[0], s[1])
            for s in logic.services(user)
        ]
    )

    when = field(
        body,
        "Appointment date and time (YYYY-MM-DD HH:MM)"
    )

    
    def save():
        patient_id = None

        if choose_patient:
            selected_patient = patient_box.get()

            if selected_patient not in patient_map:
                raise ValueError(
                    "Please select a patient."
                )

            patient_id = patient_map[selected_patient]

        selected_doctor = doctor_box.get()
        selected_service = service_box.get()

        if selected_doctor not in doctor_map:
            raise ValueError(
                "Please select a doctor."
            )

        if selected_service not in service_map:
            raise ValueError(
                "Please select a service."
            )

        appointment_time = when.get().strip()

        if not appointment_time:
            raise ValueError(
                "Please enter the appointment date and time."
            )

        logic.book(
            user,
            patient_id,
            doctor_map[selected_doctor],
            service_map[selected_service],
            appointment_time
        )


    action(
        body,
        "Confirm Appointment",
        lambda: execute(save, refresh)
    ).pack(anchor="w", pady=20)
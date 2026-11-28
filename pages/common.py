import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

from pages.design import (
    PRIMARY, PRIMARY_DARK, PRIMARY_LIGHT,
    BG, WHITE, TEXT, MUTED, BORDER,
    GREEN, GREEN_LIGHT,
    RED, RED_LIGHT,
    ORANGE, FONT,
    metric_cards, calendar_panel,
    status_chart, bar_chart
)


PATIENT_COLUMNS = (
    "ID",
    "Full name",
    "Date of birth",
    "Phone",
    "Email",
    "Registered"
)

APPOINTMENT_COLUMNS = (
    "ID",
    "Patient",
    "Healthcare professional",
    "Service",
    "Date and time",
    "Status"
)

def get_appointments(logic, user):

    if hasattr(logic, "list_appointments"):
        return logic.list_appointments(user)

    return logic.visible_appointments(user)


def get_patients(logic, user, search=""):

    if hasattr(logic, "list_patients"):
        return logic.list_patients(user, search)

    return logic.patients(user, search)


def get_staff(logic, user):

    if hasattr(logic, "list_staff"):
        return logic.list_staff(user)

    return logic.staff(user)


def get_services(logic, user):

    if hasattr(logic, "list_services"):
        return logic.list_services(user)

    return logic.services(user)


def get_doctors(logic, user):

    if hasattr(logic, "list_doctors"):
        return logic.list_doctors(user)

    return logic.doctors(user)


def get_accounts(logic, user):

    if hasattr(logic, "list_accounts"):
        return logic.list_accounts(user)

    return logic.accounts(user)

def heading(parent, title, subtitle=""):

    container = tk.Frame(parent, bg=BG)
    container.pack(fill="x", pady=(0, 20))

    tk.Label(
        container,
        text=title,
        bg=BG,
        fg=TEXT,
        font=(FONT, 28, "bold")
    ).pack(anchor="w")

    if subtitle:

        tk.Label(
            container,
            text=subtitle,
            bg=BG,
            fg=MUTED,
            font=(FONT, 12),
            wraplength=950,
            justify="left"
        ).pack(anchor="w", pady=(6, 0))


def welcome(parent, name, subtitle):

    heading(
        parent,
        f"Welcome back, {name}",
        subtitle
    )

def section(parent, title):

    outer = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    outer.pack(fill="x", pady=(0, 16))

    body = tk.Frame(
        outer,
        bg=WHITE,
        padx=18,
        pady=18
    )

    body.pack(fill="both", expand=True)

    tk.Label(
        body,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 15, "bold")
    ).pack(anchor="w", pady=(0, 16))

    return body


def note(parent, text):

    label = tk.Label(
        parent,
        text=text,
        bg=WHITE,
        fg=MUTED,
        font=(FONT, 11),
        justify="left",
        wraplength=650
    )

    label.pack(anchor="w", pady=(4, 10))

    return label


def split(parent):

    container = tk.Frame(parent, bg=BG)
    container.pack(fill="x")

    container.grid_columnconfigure(0, weight=3)
    container.grid_columnconfigure(1, weight=2)

    left = tk.Frame(container, bg=BG)
    right = tk.Frame(container, bg=BG)

    left.grid(
        row=0,
        column=0,
        sticky="nsew",
        padx=(0, 8)
    )

    right.grid(
        row=0,
        column=1,
        sticky="nsew",
        padx=(8, 0)
    )

    return left, right

def field(parent, title, value="", show=None):

    tk.Label(
        parent,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 11, "bold")
    ).pack(anchor="w", pady=(8, 5))

    entry = tk.Entry(
        parent,
        bg="#FAFAFD",
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        highlightbackground=BORDER,
        highlightcolor=PRIMARY,
        highlightthickness=1,
        font=(FONT, 12)
    )

    if show is not None:
        entry.configure(show=show)

    entry.pack(fill="x", ipady=9, pady=(0, 8))

    entry.insert(0, str(value))

    return entry


def dropdown(parent, title, values):

    tk.Label(
        parent,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 11, "bold")
    ).pack(anchor="w", pady=(8, 5))

    box = ttk.Combobox(
        parent,
        values=list(values),
        state="readonly",
        font=(FONT, 11)
    )

    box.pack(fill="x", pady=(0, 8))

    box.set("")

    return box

def button(parent, title, command, primary=True):

    background = PRIMARY if primary else PRIMARY_LIGHT
    foreground = WHITE if primary else PRIMARY

    widget = tk.Label(
        parent,
        text=title,
        bg=background,
        fg=foreground,
        font=(FONT, 11, "bold"),
        padx=18,
        pady=11,
        cursor="hand2",
        takefocus=True
    )

    widget.bind(
        "<Button-1>",
        lambda event: command()
    )

    widget.bind(
        "<Return>",
        lambda event: command()
    )

    widget.bind(
        "<space>",
        lambda event: command()
    )

    widget.bind(
        "<Enter>",
        lambda event: widget.configure(
            bg=PRIMARY_DARK if primary else "#DDDDFF"
        )
    )

    widget.bind(
        "<Leave>",
        lambda event: widget.configure(bg=background)
    )

    return widget

def run(action, refresh=None):

    try:

        action()

    except (ValueError, PermissionError) as error:

        messagebox.showwarning(
            "Unable to complete operation",
            str(error)
        )

        return False

    except Exception as error:

        messagebox.showerror(
            "Application error",
            str(error)
        )

        return False

    messagebox.showinfo(
        "Success",
        "The operation was completed successfully."
    )

    if refresh:
        refresh()

    return True

def table(parent, columns, rows, height=7):

    rows = list(rows)

    wrapper = tk.Frame(parent, bg=WHITE)
    wrapper.pack(fill="x", pady=(5, 0))

    wrapper.grid_columnconfigure(0, weight=1)
    wrapper.grid_rowconfigure(0, weight=1)

    identifiers = [
        f"column_{i}"
        for i in range(len(columns))
    ]

    tree = ttk.Treeview(
        wrapper,
        columns=identifiers,
        show="headings",
        height=height,
        selectmode="browse"
    )

    vertical = ttk.Scrollbar(
        wrapper,
        orient="vertical",
        command=tree.yview
    )

    horizontal = ttk.Scrollbar(
        wrapper,
        orient="horizontal",
        command=tree.xview
    )

    tree.configure(
        yscrollcommand=vertical.set,
        xscrollcommand=horizontal.set
    )

    tree.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")

    for identifier, column in zip(identifiers, columns):

        width = 145

        if column == "ID":
            width = 55

        elif column == "Email":
            width = 220

        elif column in (
            "Full name",
            "Healthcare professional",
            "Date and time"
        ):
            width = 190

        tree.heading(
            identifier,
            text=column,
            anchor="w"
        )

        tree.column(
            identifier,
            width=width,
            minwidth=50,
            anchor="w",
            stretch=column != "ID"
        )

    tree.tag_configure(
        "even",
        background=WHITE
    )

    tree.tag_configure(
        "odd",
        background="#F8F9FD"
    )

    tree.tag_configure(
        "Scheduled",
        foreground=PRIMARY
    )

    tree.tag_configure(
        "Completed",
        foreground=GREEN
    )

    tree.tag_configure(
        "Cancelled",
        foreground=RED
    )

    for index, row in enumerate(rows):

        if len(row) != len(columns):

            raise ValueError(
                f"Table column mismatch: "
                f"expected {len(columns)} values, "
                f"received {len(row)}."
            )

        values = [
            "" if value is None else str(value)
            for value in row
        ]

        tags = [
            "even" if index % 2 == 0 else "odd"
        ]

        if "Status" in columns:

            status_index = columns.index("Status")
            tags.append(values[status_index])

        tree.insert(
            "",
            "end",
            values=values,
            tags=tuple(tags)
        )

    tk.Label(
        wrapper,
        text=f"{len(rows)} record(s) found",
        bg=WHITE,
        fg=MUTED,
        font=(FONT, 10)
    ).grid(
        row=2,
        column=0,
        sticky="w",
        pady=(8, 0)
    )

    return tree


def selected(tree):

    selection = tree.selection()

    if not selection:

        raise ValueError(
            "Please select a record from the table."
        )

    return tree.item(
        selection[0],
        "values"
    )


def appointment_table(parent, rows, height=7):

    return table(
        parent,
        APPOINTMENT_COLUMNS,
        rows,
        height
    )

def today_rows(rows):

    today = date.today().isoformat()

    return [
        row for row in rows
        if str(row[4])[:10] == today
        and row[5] != "Cancelled"
    ]


def upcoming(rows):

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    result = [
        row for row in rows
        if str(row[4]).replace("T", " ")[:16] >= now
        and row[5] == "Scheduled"
    ]

    return sorted(
        result,
        key=lambda row: str(row[4])
    )

def appointment_browser(
    parent,
    rows,
    cancel_action=None
):

    body = section(parent, "Appointment directory")

    filters = tk.Frame(body, bg=WHITE)
    filters.pack(fill="x", pady=(0, 10))

    filters.grid_columnconfigure(0, weight=3)
    filters.grid_columnconfigure(1, weight=1)

    search_frame = tk.Frame(filters, bg=WHITE)
    search_frame.grid(
        row=0, column=0,
        sticky="ew", padx=(0, 12)
    )

    status_frame = tk.Frame(filters, bg=WHITE)
    status_frame.grid(
        row=0, column=1,
        sticky="ew"
    )

    search = field(
        search_frame,
        "Search appointments"
    )

    status = dropdown(
        status_frame,
        "Appointment status",
        [
            "All statuses",
            "Scheduled",
            "Completed",
            "Cancelled"
        ]
    )

    status.set("All statuses")

    results = tk.Frame(body, bg=WHITE)
    results.pack(fill="x")

    def load(event=None):

        for widget in results.winfo_children():
            widget.destroy()

        query = search.get().strip().lower()

        filtered = [
            row for row in rows
            if query in " ".join(
                str(value).lower()
                for value in row
            )
            and (
                status.get() == "All statuses"
                or row[5] == status.get()
            )
        ]

        tree = appointment_table(
            results,
            filtered,
            height=9
        )

        if cancel_action:

            def cancel_selected():

                try:

                    appointment_id = int(
                        selected(tree)[0]
                    )

                    cancel_action(appointment_id)

                except ValueError as error:

                    messagebox.showwarning(
                        "Select appointment",
                        str(error)
                    )

            button(
                results,
                "Cancel selected appointment",
                cancel_selected,
                False
            ).pack(anchor="w", pady=(12, 0))

    search.bind("<KeyRelease>", load)
    status.bind("<<ComboboxSelected>>", load)

    load()

def schedule_panel(parent, rows):

    left, right = split(parent)

    schedule = section(
        left,
        "Daily appointment schedule"
    )

    results = tk.Frame(schedule, bg=WHITE)
    results.pack(fill="x")

    def show_day(selected_date):

        for widget in results.winfo_children():
            widget.destroy()

        formatted = date.fromisoformat(
            selected_date
        ).strftime("%A, %d %B %Y")

        note(results, formatted)

        daily = [
            row for row in rows
            if str(row[4])[:10] == selected_date
            and row[5] != "Cancelled"
        ]

        daily.sort(
            key=lambda row: str(row[4])
        )

        if not daily:

            tk.Label(
                results,
                text="No appointments on this date.",
                bg=WHITE,
                fg=MUTED,
                font=(FONT, 12),
                pady=35
            ).pack()

            return

        for row in daily:

            item = tk.Frame(
                results,
                bg="#F8F9FD",
                padx=10,
                pady=10
            )

            item.pack(fill="x", pady=4)

            tk.Label(
                item,
                text=str(row[4])[11:16],
                bg=PRIMARY_LIGHT,
                fg=PRIMARY,
                font=(FONT, 12, "bold"),
                padx=10,
                pady=8
            ).pack(side="left", padx=(0, 12))

            details = tk.Frame(
                item,
                bg="#F8F9FD"
            )

            details.pack(side="left", fill="x", expand=True)

            tk.Label(
                details,
                text=row[1],
                bg="#F8F9FD",
                fg=TEXT,
                font=(FONT, 12, "bold")
            ).pack(anchor="w")

            tk.Label(
                details,
                text=f"{row[2]} · {row[3]}",
                bg="#F8F9FD",
                fg=MUTED,
                font=(FONT, 10),
                wraplength=280,
                justify="left"
            ).pack(anchor="w")

            color = (
                GREEN if row[5] == "Completed"
                else PRIMARY
            )

            tk.Label(
                item,
                text=row[5],
                bg="#F8F9FD",
                fg=color,
                font=(FONT, 10, "bold")
            ).pack(side="right")

    calendar_body = section(
        right,
        "Appointment calendar"
    )

    calendar_panel(
        calendar_body,
        rows,
        show_day
    )

    show_day(date.today().isoformat())

def shortcuts(parent, actions):

    container = tk.Frame(parent, bg=BG)
    container.pack(fill="x", pady=(0, 18))

    app = parent.winfo_toplevel().riverside_app

    for title, page in actions:

        button(
            container,
            title,
            lambda p=page: app.show_page(p),
            False
        ).pack(side="left", padx=(0, 8))

def form_dialog(
    parent,
    title,
    fields,
    save_action,
    refresh
):

    window = tk.Toplevel(parent)
    window.title(title)
    window.geometry("480x620")
    window.configure(bg=WHITE)
    window.transient(parent.winfo_toplevel())
    window.grab_set()

    body = tk.Frame(
        window,
        bg=WHITE,
        padx=24,
        pady=24
    )

    body.pack(fill="both", expand=True)

    tk.Label(
        body,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 20, "bold")
    ).pack(anchor="w", pady=(0, 12))

    inputs = []

    for label, value, options in fields:

        if options is not None:

            widget = dropdown(
                body,
                label,
                options
            )

            widget.set(value)

        else:

            widget = field(
                body,
                label,
                value,
                show="*" if label == "Password" else None
            )

        inputs.append(widget)

    def save():

        values = [
            widget.get().strip()
            for widget in inputs
        ]

        if run(lambda: save_action(*values)):

            window.destroy()
            refresh()

    button(
        body,
        "Save changes",
        save
    ).pack(fill="x", pady=(18, 8))

    button(
        body,
        "Cancel",
        window.destroy,
        False
    ).pack(fill="x")

def patient_directory(
    parent,
    user,
    logic,
    refresh,
    editable=False,
    deletable=False
):

    body = section(parent, "Patient directory")

    search = field(body, "Search by patient name")

    results = tk.Frame(body, bg=WHITE)
    results.pack(fill="x")

    def load(event=None):

        for widget in results.winfo_children():
            widget.destroy()

        rows = get_patients(
            logic,
            user,
            search.get()
        )

        tree = table(
            results,
            PATIENT_COLUMNS,
            rows,
            height=10
        )

        controls = tk.Frame(results, bg=WHITE)
        controls.pack(anchor="w", pady=12)

        def add():

            form_dialog(
                parent,
                "Register new patient",
                [
                    ("Full name", "", None),
                    ("Date of birth (YYYY-MM-DD)", "", None),
                    ("Phone", "", None),
                    ("Email", "", None)
                ],
                lambda name, dob, phone, email:
                    logic.create_patient(
                        user, name, dob, phone, email
                    ),
                refresh
            )

        def edit():

            try:

                row = selected(tree)

                form_dialog(
                    parent,
                    "Update patient details",
                    [
                        ("Full name", row[1], None),
                        ("Date of birth (YYYY-MM-DD)", row[2], None),
                        ("Phone", row[3], None),
                        ("Email", row[4], None)
                    ],
                    lambda name, dob, phone, email:
                        logic.update_patient(
                            user,
                            int(row[0]),
                            name,
                            dob,
                            phone,
                            email
                        ),
                    refresh
                )

            except ValueError as error:

                messagebox.showwarning(
                    "Select patient",
                    str(error)
                )

        def delete():

            try:

                row = selected(tree)

                confirmed = messagebox.askyesno(
                    "Delete patient",
                    f"Delete the record for {row[1]}?"
                )

                if confirmed:

                    run(
                        lambda: logic.delete_patient(
                            user, int(row[0])
                        ),
                        refresh
                    )

            except ValueError as error:

                messagebox.showwarning(
                    "Select patient",
                    str(error)
                )

        if editable:

            button(
                controls,
                "+ Register patient",
                add
            ).pack(side="left", padx=(0, 8))

            button(
                controls,
                "Edit patient",
                edit,
                False
            ).pack(side="left", padx=(0, 8))

        if deletable:

            button(
                controls,
                "Delete patient",
                delete,
                False
            ).pack(side="left")

    search.bind("<KeyRelease>", load)

    load()

def booking_page(parent, user, logic, refresh):

    body = section(parent, "New appointment")

    note(
        body,
        "Select a healthcare professional, "
        "medical service and appointment time."
    )

    patients = {}

    if user["role"] != "Patient":

        patients = {
            f"{row[0]} - {row[1]}": row[0]
            for row in get_patients(logic, user)
        }

        patient_box = dropdown(
            body,
            "Select patient",
            patients.keys()
        )

    doctors = {
        f"{row[0]} - {row[1]}": row[0]
        for row in get_doctors(logic, user)
    }

    services = {
        f"{row[1]} (£{row[2]})": row[0]
        for row in get_services(logic, user)
    }

    doctor_box = dropdown(
        body,
        "Healthcare professional",
        doctors.keys()
    )

    service_box = dropdown(
        body,
        "Medical service",
        services.keys()
    )

    appointment_date = field(
        body,
        "Appointment date (YYYY-MM-DD)"
    )

    appointment_time = field(
        body,
        "Appointment time (HH:MM)"
    )

    calendar_body = section(
        parent,
        "Select appointment date"
    )

    def choose_date(value):

        appointment_date.delete(0, "end")
        appointment_date.insert(0, value)

    calendar_panel(
        calendar_body,
        [],
        choose_date
    )

    def save():

        if user["role"] == "Patient":

            patient_id = user.get("patient_id")

        else:

            patient_id = patients.get(
                patient_box.get()
            )

        doctor_id = doctors.get(
            doctor_box.get()
        )

        service_id = services.get(
            service_box.get()
        )

        date_time = (
            appointment_date.get().strip()
            + " "
            + appointment_time.get().strip()
        )

        logic.book(
            user,
            patient_id,
            doctor_id,
            service_id,
            date_time
        )

    button(
        body,
        "Confirm appointment",
        lambda: run(save, refresh)
    ).pack(anchor="w", pady=(15, 0))


def cancel_appointment(
    logic,
    user,
    appointment_id,
    refresh
):

    confirmed = messagebox.askyesno(
        "Cancel appointment",
        "Are you sure you want to cancel "
        "this appointment?"
    )

    if confirmed:

        run(
            lambda: logic.cancel(
                user,
                appointment_id
            ),
            refresh
        )

def view_consultation(logic, user, tree):

    try:

        appointment_id = int(
            selected(tree)[0]
        )

        record = logic.view_record(
            user,
            appointment_id
        )

        if not record:

            messagebox.showinfo(
                "Consultation record",
                "No consultation record is available."
            )

            return

        follow_up = (
            str(record[2]).strip().lower()
            in ("yes", "true", "1")
        )

        messagebox.showinfo(
            "Consultation record",
            f"Notes:\n{record[0]}"
            f"\n\nOutcome:\n{record[1]}"
            f"\n\nFollow-up required: "
            f"{'Yes' if follow_up else 'No'}"
        )

    except (ValueError, PermissionError) as error:

        messagebox.showwarning(
            "Unable to view record",
            str(error)
        )
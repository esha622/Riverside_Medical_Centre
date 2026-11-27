import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date

from pages.design import (
    BG, WHITE, NAVY, TEXT, MUTED,
    TEAL, TEAL_LIGHT, BORDER,
    GREEN, RED, ORANGE, FONT,
    metric_cards, bar_chart
)


def heading(parent, title, subtitle=""):

    tk.Label(
        parent,
        text=title,
        bg=BG,
        fg=NAVY,
        font=(FONT, 24, "bold")
    ).pack(anchor="w", pady=(0, 5))

    if subtitle:

        tk.Label(
            parent,
            text=subtitle,
            bg=BG,
            fg=MUTED,
            font=(FONT, 11)
        ).pack(anchor="w", pady=(0, 20))


def section(parent, title):

    frame = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    frame.pack(fill="x", pady=(0, 15))

    tk.Label(
        frame,
        text=title,
        bg=WHITE,
        fg=NAVY,
        font=(FONT, 13, "bold")
    ).pack(
        anchor="w",
        padx=18,
        pady=(16, 8)
    )

    body = tk.Frame(frame, bg=WHITE)

    body.pack(
        fill="both",
        expand=True,
        padx=18,
        pady=(0, 16)
    )

    return body


def note(parent, text):

    tk.Label(
        parent,
        text=text,
        bg=parent.cget("bg"),
        fg=MUTED,
        font=(FONT, 10),
        justify="left",
        wraplength=440
    ).pack(anchor="w", pady=(4, 10))


def field(parent, title, initial="", secret=False):

    tk.Label(
        parent,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 10, "bold")
    ).pack(anchor="w", pady=(10, 5))

    entry = ttk.Entry(
        parent,
        show="•" if secret else ""
    )

    entry.pack(fill="x")

    if initial != "":
        entry.insert(0, str(initial))

    return entry


def choice(parent, title, pairs):

    tk.Label(
        parent,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 10, "bold")
    ).pack(anchor="w", pady=(10, 5))

    mapping = {
        f"{name} (ID {identifier})": identifier
        for identifier, name in pairs
    }

    combo = ttk.Combobox(
        parent,
        values=list(mapping),
        state="readonly"
    )

    combo.pack(fill="x")

    # No automatic selection
    combo.set("")

    return combo, mapping


def simple_choice(parent, title, values):

    tk.Label(
        parent,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=(FONT, 10, "bold")
    ).pack(anchor="w", pady=(10, 5))

    combo = ttk.Combobox(
        parent,
        values=values,
        state="readonly"
    )

    combo.pack(fill="x")
    combo.set("")

    return combo


def button(parent, title, command, primary=True):

    return ttk.Button(
        parent,
        text=title,
        command=command,
        style=(
            "Primary.TButton"
            if primary
            else "Secondary.TButton"
        )
    )


def format_cell(value):

    if value is None:
        return ""

    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M")

    if isinstance(value, date):
        return value.isoformat()

    return str(value)


def table(parent, headers, rows, height=7):

    clean_rows = []

    for row in rows:

        if isinstance(row, str):
            values = (row,)
        else:
            values = tuple(row)

        if len(values) != len(headers):

            raise ValueError(
                "Table column mismatch: "
                f"expected {len(headers)} values, "
                f"received {len(values)}."
            )

        clean_rows.append(
            tuple(format_cell(value) for value in values)
        )

    wrapper = tk.Frame(parent, bg=WHITE)
    wrapper.pack(fill="x", pady=8)

    visible_rows = max(
        1,
        min(height, len(clean_rows))
    )

    tree = ttk.Treeview(
        wrapper,
        columns=headers,
        show="headings",
        height=visible_rows,
        selectmode="browse"
    )

    widths = {
        "ID": 55,
        "Patient": 155,
        "Doctor": 150,
        "Name": 170,
        "Display Name": 180,
        "Service": 180,
        "Date / Time": 145,
        "Status": 105,
        "Email": 200,
        "Phone": 130,
        "DOB": 105,
        "Bookings": 90,
        "Fee (£)": 95,
        "Role": 115,
        "Patient ID": 80,
        "Staff ID": 80
    }

    for header in headers:

        tree.heading(header, text=header)

        tree.column(
            header,
            width=widths.get(header, 135),
            minwidth=55,
            stretch=True,
            anchor="w"
        )

    for index, row in enumerate(clean_rows):

        tag = "even" if index % 2 == 0 else "odd"

        tree.insert(
            "",
            "end",
            values=row,
            tags=(tag,)
        )

    tree.tag_configure(
        "even",
        background=WHITE
    )

    tree.tag_configure(
        "odd",
        background="#F6F9FA"
    )

    wrapper.columnconfigure(0, weight=1)

    tree.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    horizontal = ttk.Scrollbar(
        wrapper,
        orient="horizontal",
        command=tree.xview
    )

    horizontal.grid(
        row=1,
        column=0,
        sticky="ew"
    )

    tree.configure(
        xscrollcommand=horizontal.set
    )

    if len(clean_rows) > visible_rows:

        vertical = ttk.Scrollbar(
            wrapper,
            orient="vertical",
            command=tree.yview
        )

        vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        tree.configure(
            yscrollcommand=vertical.set
        )

    if not clean_rows:

        note(
            parent,
            "No records found."
        )

    return tree


def selected(tree):

    selection = tree.selection()

    if not selection:
        raise ValueError("Please select a record first.")

    return tree.item(
        selection[0],
        "values"
    )


def run(operation, refresh):

    try:

        result = operation()

        if result is False:
            return

        messagebox.showinfo(
            "Success",
            "Changes saved successfully."
        )

        refresh()

    except (ValueError, PermissionError) as error:

        messagebox.showwarning(
            "Unable to continue",
            str(error)
        )

    except Exception as error:

        messagebox.showerror(
            "Application error",
            f"{type(error).__name__}: {error}"
        )


def metrics(parent, values):

    items = [
        (title, value, "", "dashboard")
        for title, value in values
    ]

    metric_cards(parent, items)


def welcome(parent, name, description):

    frame = tk.Frame(
        parent,
        bg=TEAL_LIGHT,
        padx=20,
        pady=18
    )

    frame.pack(fill="x", pady=(0, 18))

    tk.Label(
        frame,
        text=f"Hello, {name}!",
        bg=TEAL_LIGHT,
        fg=NAVY,
        font=(FONT, 23, "bold")
    ).pack(anchor="w")

    tk.Label(
        frame,
        text=description,
        bg=TEAL_LIGHT,
        fg=TEAL,
        font=(FONT, 11),
        wraplength=650,
        justify="left"
    ).pack(anchor="w", pady=(6, 0))


def shortcuts(parent, actions):

    row = tk.Frame(parent, bg=BG)
    row.pack(fill="x", pady=(0, 16))

    for label, destination in actions:

        button(
            row,
            label,
            lambda page=destination: parent.navigate(page)
        ).pack(
            side="left",
            padx=(0, 8)
        )


def split(parent):

    row = tk.Frame(parent, bg=BG)
    row.pack(fill="x")

    row.columnconfigure(0, weight=3)
    row.columnconfigure(1, weight=2)

    left = tk.Frame(row, bg=BG)
    right = tk.Frame(row, bg=BG)

    left.grid(
        row=0,
        column=0,
        sticky="nsew",
        padx=(0, 12)
    )

    right.grid(
        row=0,
        column=1,
        sticky="nsew"
    )

    return left, right


def bars(parent, rows):

    bar_chart(parent, rows)


def appointment_table(parent, rows, height=6):

    return table(
        parent,
        (
            "ID",
            "Patient",
            "Doctor",
            "Service",
            "Date / Time",
            "Status"
        ),
        rows,
        height
    )


def parse_datetime(value):

    if isinstance(value, datetime):
        return value

    return datetime.fromisoformat(str(value))


def upcoming(rows):

    now = datetime.now()

    return sorted(
        [
            row for row in rows
            if row[5] == "Scheduled"
            and parse_datetime(row[4]) >= now
        ],
        key=lambda row: parse_datetime(row[4])
    )


def today_rows(rows):

    return [
        row for row in rows
        if parse_datetime(row[4]).date() == date.today()
    ]


def appointment_browser(parent, rows, cancel=None):

    body = section(parent, "Appointment directory")

    search = field(
        body,
        "Search patient, doctor, service or date"
    )

    statuses = sorted(
        {str(row[5]) for row in rows}
        | {"Scheduled", "Completed", "Cancelled"}
    )

    status = simple_choice(
        body,
        "Appointment status",
        ["All statuses"] + statuses
    )

    status.set("All statuses")

    results = tk.Frame(body, bg=WHITE)
    results.pack(fill="x", pady=8)

    count_label = tk.Label(
        body,
        bg=WHITE,
        fg=MUTED
    )

    count_label.pack(anchor="w")

    def load(event=None):

        for widget in results.winfo_children():
            widget.destroy()

        query = search.get().strip().lower()

        filtered = [
            row for row in rows
            if query in " ".join(map(str, row)).lower()
            and (
                status.get() == "All statuses"
                or row[5] == status.get()
            )
        ]

        count_label.configure(
            text=f"{len(filtered)} appointment(s) found"
        )

        tree = appointment_table(
            results,
            filtered,
            height=8
        )

        if cancel:

            def cancel_selected():

                try:

                    row = selected(tree)

                    if row[5] != "Scheduled":
                        raise ValueError(
                            "Only scheduled appointments "
                            "can be cancelled."
                        )

                    confirmed = messagebox.askyesno(
                        "Confirm cancellation",
                        f"Cancel appointment #{row[0]}?"
                    )

                    if confirmed:
                        cancel(int(row[0]))

                except ValueError as error:

                    messagebox.showwarning(
                        "Appointment selection",
                        str(error)
                    )

            button(
                results,
                "Cancel selected appointment",
                cancel_selected,
                False
            ).pack(anchor="w", pady=8)

    search.bind("<KeyRelease>", load)
    status.bind("<<ComboboxSelected>>", load)

    load()


def booking_form(
    parent,
    user,
    logic,
    refresh,
    patient_required
):

    left, right = split(parent)

    form = section(left, "Appointment details")

    patient_box = None
    patient_ids = {}

    if patient_required:

        patient_box, patient_ids = choice(
            form,
            "Select patient",
            [
                (row[0], row[1])
                for row in logic.list_patients(user)
            ]
        )

    doctor_box, doctor_ids = choice(
        form,
        "Select doctor",
        [
            (row[0], row[1])
            for row in logic.list_professionals(user)
        ]
    )

    services = logic.list_services(user)

    service_box, service_ids = choice(
        form,
        "Select medical service",
        [(row[0], row[1]) for row in services]
    )

    appointment_date = field(
        form,
        "Appointment date (YYYY-MM-DD)"
    )

    appointment_time = field(
        form,
        "Appointment time (HH:MM)"
    )

    summary = section(right, "Booking summary")

    summary_label = tk.Label(
        summary,
        text="Select appointment details to continue.",
        bg=WHITE,
        fg=TEXT,
        justify="left",
        wraplength=280,
        font=(FONT, 11)
    )

    summary_label.pack(anchor="w", pady=10)

    def update_summary(event=None):

        service_id = service_ids.get(
            service_box.get()
        )

        fee = next(
            (
                row[2] for row in services
                if row[0] == service_id
            ),
            None
        )

        fee_text = (
            f"£{float(fee):.2f}"
            if fee is not None
            else "Not selected"
        )

        patient_name = (
            patient_box.get()
            if patient_required
            else user["name"]
        )

        summary_label.configure(
            text=(
                f"Patient\n{patient_name or 'Not selected'}"
                f"\n\nDoctor\n"
                f"{doctor_box.get() or 'Not selected'}"
                f"\n\nService\n"
                f"{service_box.get() or 'Not selected'}"
                f"\n\nDate\n"
                f"{appointment_date.get() or 'Not entered'}"
                f"\n\nTime\n"
                f"{appointment_time.get() or 'Not entered'}"
                f"\n\nListed service fee\n{fee_text}"
            )
        )

    for combo in (doctor_box, service_box):

        combo.bind(
            "<<ComboboxSelected>>",
            update_summary
        )

    if patient_box:

        patient_box.bind(
            "<<ComboboxSelected>>",
            update_summary
        )

    appointment_date.bind(
        "<KeyRelease>",
        update_summary
    )

    appointment_time.bind(
        "<KeyRelease>",
        update_summary
    )

    note(
        form,
        "Booking availability is checked when "
        "the appointment is confirmed."
    )

    def submit():

        if doctor_box.get() not in doctor_ids:
            raise ValueError("Select a doctor.")

        if service_box.get() not in service_ids:
            raise ValueError("Select a service.")

        patient_id = None

        if patient_required:

            if patient_box.get() not in patient_ids:
                raise ValueError("Select a patient.")

            patient_id = patient_ids[patient_box.get()]

        when = (
            appointment_date.get().strip()
            + " "
            + appointment_time.get().strip()
        )

        try:

            datetime.strptime(
                when,
                "%Y-%m-%d %H:%M"
            )

        except ValueError:

            raise ValueError(
                "Enter a valid appointment date and time."
            )

        logic.book(
            user,
            patient_id,
            doctor_ids[doctor_box.get()],
            service_ids[service_box.get()],
            when
        )

    button(
        form,
        "Confirm appointment",
        lambda: run(submit, refresh)
    ).pack(fill="x", pady=(12, 0))


def patient_management(
    parent,
    user,
    logic,
    refresh,
    allow_delete=False
):

    body = section(parent, "Patient directory")

    search = field(
        body,
        "Search by name, email or phone"
    )

    results = tk.Frame(body, bg=WHITE)
    results.pack(fill="x")

    form = section(parent, "Register or update patient")

    name = field(form, "Full name")
    email = field(form, "Email address")
    phone = field(form, "Phone number")
    dob = field(form, "Date of birth (YYYY-MM-DD)")

    state = {"id": None}

    def clear_form():

        state["id"] = None

        for entry in (name, email, phone, dob):
            entry.delete(0, "end")

    def populate(event=None):

        state["id"] = None

        for widget in results.winfo_children():
            widget.destroy()

        tree = table(
            results,
            ("ID", "Name", "Email", "Phone", "DOB"),
            logic.list_patients(user, search.get())
        )

        def select_row(event):

            try:

                row = selected(tree)

                state["id"] = int(row[0])

                for entry, value in zip(
                    (name, email, phone, dob),
                    row[1:5]
                ):

                    entry.delete(0, "end")
                    entry.insert(0, value)

            except ValueError:
                pass

        tree.bind(
            "<<TreeviewSelect>>",
            select_row
        )

    search.bind("<KeyRelease>", populate)

    populate()

    controls = tk.Frame(form, bg=WHITE)
    controls.pack(anchor="w", pady=15)

    def register():

        logic.create_patient(
            user,
            name.get(),
            email.get(),
            phone.get(),
            dob.get()
        )

    def update():

        if state["id"] is None:
            raise ValueError("Select a patient first.")

        logic.update_patient(
            user,
            state["id"],
            name.get(),
            email.get(),
            phone.get(),
            dob.get()
        )

    button(
        controls,
        "Register patient",
        lambda: run(register, refresh)
    ).pack(side="left", padx=(0, 8))

    button(
        controls,
        "Update selected",
        lambda: run(update, refresh),
        False
    ).pack(side="left", padx=(0, 8))

    button(
        controls,
        "Clear form",
        clear_form,
        False
    ).pack(side="left", padx=(0, 8))

    if allow_delete:

        def delete():

            if state["id"] is None:
                raise ValueError("Select a patient first.")

            if not messagebox.askyesno(
                "Confirm deletion",
                "Delete the selected patient?"
            ):
                return False

            logic.delete_patient(
                user,
                state["id"]
            )

        button(
            controls,
            "Delete selected",
            lambda: run(delete, refresh),
            False
        ).pack(side="left")
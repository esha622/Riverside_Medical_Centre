import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import traceback

from pages import admin, doctor, receptionist, patient

from pages.design import (
    configure_theme,
    draw_icon,
    BG, WHITE, NAVY, TEXT,
    MUTED, TEAL, TEAL_LIGHT,
    BORDER, FONT
)

from pages.common import button


PAGES = {
    "Administrator": (
        admin.SECTIONS,
        admin.show_admin
    ),

    "Doctor": (
        doctor.SECTIONS,
        doctor.show_doctor
    ),

    "Receptionist": (
        receptionist.SECTIONS,
        receptionist.show_receptionist
    ),

    "Patient": (
        patient.SECTIONS,
        patient.show_patient
    )
}


ICONS = {
    "Overview": "dashboard",
    "Patients": "patients",
    "My Patients": "patients",
    "Staff": "staff",
    "Services": "services",
    "Appointments": "calendar",
    "My Appointments": "calendar",
    "Manage Appointments": "calendar",
    "Book Appointment": "add",
    "Reports": "reports",
    "Accounts": "accounts",
    "Consultation Records": "records",
    "My Records": "records"
}


class RiversideGUI:

    def __init__(self, root, logic):

        self.root = root
        self.logic = logic

        self.user = None
        self.section = "Overview"

        self.root.title(
            "Riverside Medical Centre"
        )

        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()

        width = min(1350, screen_width - 60)
        height = min(850, screen_height - 100)

        self.root.geometry(
            f"{width}x{height}"
        )

        self.root.minsize(950, 620)
        self.root.configure(bg=BG)

        configure_theme(root)

        self.show_login()

    def clear(self):

        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")

        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):

        self.user = None

        self.clear()

        outer = tk.Frame(
            self.root,
            bg=BG
        )

        outer.pack(
            fill="both",
            expand=True
        )

        card = tk.Frame(
            outer,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=470,
            height=520
        )

        logo = tk.Canvas(
            card,
            width=62,
            height=62,
            bg=WHITE,
            highlightthickness=0
        )

        logo.pack(pady=(30, 12))

        logo.create_oval(
            1, 1, 61, 61,
            fill=TEAL_LIGHT,
            outline=""
        )

        logo.create_rectangle(
            26, 13, 36, 49,
            fill=TEAL,
            outline=""
        )

        logo.create_rectangle(
            13, 26, 49, 36,
            fill=TEAL,
            outline=""
        )

        tk.Label(
            card,
            text="Riverside",
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 27, "bold")
        ).pack()

        tk.Label(
            card,
            text="MEDICAL CENTRE",
            bg=WHITE,
            fg=TEAL,
            font=(FONT, 11, "bold")
        ).pack()

        tk.Label(
            card,
            text="Sign in to your account",
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 12)
        ).pack(pady=(15, 20))

        form = tk.Frame(card, bg=WHITE)
        form.pack(fill="x", padx=48)

        tk.Label(
            form,
            text="Username",
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 10, "bold")
        ).pack(anchor="w")

        username = ttk.Entry(form)
        username.pack(fill="x", pady=(5, 15))

        tk.Label(
            form,
            text="Password",
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 10, "bold")
        ).pack(anchor="w")

        password = ttk.Entry(
            form,
            show="•"
        )

        password.pack(
            fill="x",
            pady=(5, 8)
        )

        visible = tk.BooleanVar(value=False)

        ttk.Checkbutton(
            form,
            text="Show password",
            variable=visible,
            command=lambda: password.configure(
                show="" if visible.get() else "•"
            )
        ).pack(anchor="w")

        error_label = tk.Label(
            form,
            text="",
            bg=WHITE,
            fg="#B91C1C",
            wraplength=350
        )

        error_label.pack(pady=5)

        def sign_in(event=None):

            try:

                if not username.get().strip():
                    raise ValueError(
                        "Enter your username."
                    )

                if not password.get():
                    raise ValueError(
                        "Enter your password."
                    )

                self.user = self.logic.login(
                    username.get().strip(),
                    password.get()
                )

                self.section = "Overview"

                self.show_dashboard()

            except (ValueError, PermissionError) as error:

                error_label.configure(
                    text=str(error)
                )

        button(
            form,
            "Sign in",
            sign_in
        ).pack(fill="x", pady=(5, 0))

        username.bind("<Return>", sign_in)
        password.bind("<Return>", sign_in)

        username.focus_set()

    def navigate(self, page):

        self.section = page
        self.show_dashboard()

    def navigation_item(self, parent, title):

        active = title == self.section

        background = (
            TEAL_LIGHT if active else WHITE
        )

        foreground = (
            TEAL if active else MUTED
        )

        item = tk.Frame(
            parent,
            bg=background,
            cursor="hand2"
        )

        item.pack(
            fill="x",
            padx=12,
            pady=3
        )

        indicator = tk.Frame(
            item,
            width=3,
            bg=TEAL if active else background
        )

        indicator.pack(
            side="left",
            fill="y"
        )

        icon = draw_icon(
            item,
            ICONS.get(title, "dashboard"),
            foreground,
            background
        )

        icon.pack(
            side="left",
            padx=(12, 8),
            pady=10
        )

        label = tk.Label(
            item,
            text=title,
            bg=background,
            fg=foreground,
            font=(
                FONT,
                11,
                "bold" if active else "normal"
            ),
            cursor="hand2"
        )

        label.pack(side="left")

        def open_page(event=None):
            self.navigate(title)

        for widget in (
            item, icon, label, indicator
        ):

            widget.bind(
                "<Button-1>",
                open_page
            )

    def show_dashboard(self):

        if not self.user:

            self.show_login()
            return

        self.clear()

        sections, renderer = PAGES[
            self.user["role"]
        ]

        if self.section not in sections:
            self.section = "Overview"

        sidebar = tk.Frame(
            self.root,
            bg=WHITE,
            width=225,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        sidebar.pack(
            side="left",
            fill="y"
        )

        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=WHITE)
        brand.pack(fill="x", padx=20, pady=25)

        draw_icon(
            brand,
            "services",
            TEAL
        ).pack(side="left")

        tk.Label(
            brand,
            text="Riverside",
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 19, "bold")
        ).pack(side="left", padx=6)

        tk.Label(
            sidebar,
            text=self.user["role"].upper(),
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 9, "bold")
        ).pack(
            anchor="w",
            padx=24,
            pady=(0, 15)
        )

        for title in sections:

            self.navigation_item(
                sidebar,
                title
            )

        profile = tk.Frame(
            sidebar,
            bg=BG,
            padx=12,
            pady=12
        )

        profile.pack(
            side="bottom",
            fill="x",
            padx=12,
            pady=15
        )

        initials = "".join(
            word[0].upper()
            for word in self.user["name"].split()[:2]
        )

        tk.Label(
            profile,
            text=initials,
            bg=TEAL_LIGHT,
            fg=TEAL,
            font=(FONT, 15, "bold"),
            padx=12,
            pady=8
        ).pack(anchor="w")

        tk.Label(
            profile,
            text=self.user["name"],
            bg=BG,
            fg=NAVY,
            wraplength=175,
            font=(FONT, 10, "bold")
        ).pack(anchor="w", pady=(8, 3))

        tk.Label(
            profile,
            text=self.user["role"],
            bg=BG,
            fg=MUTED
        ).pack(anchor="w")

        button(
            profile,
            "Sign out",
            self.show_login,
            False
        ).pack(fill="x", pady=(12, 0))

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
            height=58
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Riverside Medical Centre",
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 12, "bold")
        ).pack(side="left", padx=24)

        tk.Label(
            header,
            text=date.today().strftime(
                "%A, %d %B %Y"
            ),
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 10)
        ).pack(side="right", padx=24)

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

        scrollbar.pack(
            side="right",
            fill="y"
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        content = tk.Frame(canvas, bg=BG)

        content.navigate = self.navigate

        window = canvas.create_window(
            (22, 20),
            window=content,
            anchor="nw"
        )

        def resize(event):

            canvas.itemconfigure(
                window,
                width=max(300, event.width - 44)
            )

        def update_scroll(event=None):

            canvas.configure(
                scrollregion=canvas.bbox("all")
            )

        canvas.bind(
            "<Configure>",
            resize
        )

        content.bind(
            "<Configure>",
            update_scroll
        )

        def mouse_scroll(event):

            if getattr(event, "num", None) == 4:
                direction = -1

            elif getattr(event, "num", None) == 5:
                direction = 1

            else:

                if not event.delta:
                    return

                direction = (
                    -1 if event.delta > 0 else 1
                )

            canvas.yview_scroll(
                direction,
                "units"
            )

        canvas.bind_all(
            "<MouseWheel>",
            mouse_scroll
        )

        canvas.bind_all(
            "<Button-4>",
            mouse_scroll
        )

        canvas.bind_all(
            "<Button-5>",
            mouse_scroll
        )

        try:

            renderer(
                content,
                self.user,
                self.logic,
                self.section,
                self.show_dashboard
            )

        except Exception as error:

            traceback.print_exc()

            tk.Label(
                content,
                text=f"Unable to load page: {error}",
                bg=BG,
                fg="#B91C1C",
                wraplength=650
            ).pack(anchor="w", pady=20)

        canvas.yview_moveto(0)
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import traceback

from pages.design import (
    PRIMARY, PRIMARY_DARK, PRIMARY_LIGHT,
    BG, WHITE, TEXT, MUTED, BORDER,
    FONT, icon, configure_styles
)

from pages.common import (
    field, dropdown, button
)

from pages import admin
from pages import doctor
from pages import receptionist
from pages import patient


ROLE_PAGES = {
    "Administrator": admin,
    "Doctor": doctor,
    "Receptionist": receptionist,
    "Patient": patient
}


class RiversideGUI:

    def __init__(self, root, logic):

        self.root = root
        self.logic = logic
        self.user = None
        self.current_page = "Overview"

        self.root.riverside_app = self

        self.root.title(
            "Riverside Medical Centre"
        )

        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()

        width = min(1440, screen_width - 50)
        height = min(950, screen_height - 100)

        x = (screen_width - width) // 2
        y = (screen_height - height) // 2

        self.root.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        self.root.minsize(1000, 650)

        configure_styles(root)

        self.show_login()

    def clear(self):

        self.root.unbind("<Return>")

        for widget in self.root.winfo_children():
            widget.destroy()

    def brand(self, parent, background=WHITE):

        container = tk.Frame(
            parent,
            bg=background
        )

        icon(
            container,
            "medical",
            color=PRIMARY,
            background=PRIMARY_LIGHT,
            size=42
        ).pack(side="left", padx=(0, 10))

        text_frame = tk.Frame(
            container,
            bg=background
        )

        text_frame.pack(side="left")

        tk.Label(
            text_frame,
            text="Riverside",
            bg=background,
            fg=TEXT,
            font=(FONT, 21, "bold")
        ).pack(anchor="w")

        tk.Label(
            text_frame,
            text="MEDICAL CENTRE",
            bg=background,
            fg=MUTED,
            font=(FONT, 9, "bold")
        ).pack(anchor="w")

        return container

    def show_login(self):

        self.clear()
        self.user = None

        self.root.configure(bg="#E9EBF0")

        wrapper = tk.Frame(
            self.root,
            bg=WHITE,
            padx=14,
            pady=14
        )

        wrapper.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=22
        )

        wrapper.grid_columnconfigure(
            0, weight=1, uniform="login"
        )

        wrapper.grid_columnconfigure(
            1, weight=1, uniform="login"
        )

        wrapper.grid_rowconfigure(0, weight=1)

        left = tk.Frame(wrapper, bg=WHITE)

        left.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        right = tk.Frame(
            wrapper,
            bg=PRIMARY
        )

        right.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.brand(left).pack(
            anchor="nw",
            padx=25,
            pady=20
        )

        form = tk.Frame(left, bg=WHITE)

        form.place(
            relx=0.5,
            rely=0.50,
            anchor="center",
            relwidth=0.76
        )

        tk.Label(
            form,
            text="Welcome back",
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 30, "bold")
        ).pack(pady=(0, 10))

        tk.Label(
            form,
            text="Sign in to access your healthcare portal.",
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 11),
            wraplength=350
        ).pack(pady=(0, 24))

        role = dropdown(
            form,
            "Account role",
            [
                "Administrator",
                "Doctor",
                "Receptionist",
                "Patient"
            ]
        )

        username = field(
            form,
            "Username"
        )

        password = field(
            form,
            "Password",
            show="*"
        )

        visible = tk.BooleanVar(value=False)

        def toggle_password():

            password.configure(
                show="" if visible.get() else "*"
            )

        ttk.Checkbutton(
            form,
            text="Show password",
            variable=visible,
            command=toggle_password
        ).pack(anchor="w", pady=6)

        error_label = tk.Label(
            form,
            text="",
            bg=WHITE,
            fg="#DC5262",
            font=(FONT, 10),
            wraplength=350,
            justify="left"
        )

        error_label.pack(anchor="w", pady=6)

        def login():

            error_label.configure(text="")

            if not role.get():

                error_label.configure(
                    text="Please select your account role."
                )

                return

            if not username.get().strip() or not password.get():

                error_label.configure(
                    text="Enter your username and password."
                )

                return

            try:

                account = self.logic.login(
                    username.get().strip(),
                    password.get()
                )

                if not account:

                    raise ValueError(
                        "Invalid username or password."
                    )

                if account["role"] != role.get():

                    raise ValueError(
                        "The selected role does not match "
                        "your account."
                    )

                self.user = account

                password.delete(0, "end")

                self.show_dashboard()

            except (ValueError, PermissionError) as error:

                error_label.configure(
                    text=str(error)
                )

            except Exception:

                traceback.print_exc()

                error_label.configure(
                    text="Unable to sign in. "
                         "Check the application terminal."
                )

        button(
            form,
            "Sign in",
            login
        ).pack(fill="x", pady=(12, 18))

        tk.Label(
            form,
            text="Authorised access only",
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 10)
        ).pack()

        self.root.bind(
            "<Return>",
            lambda event: login()
        )

        username.focus_set()

        tk.Label(
            left,
            text="© 2026 Riverside Medical Centre",
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 10)
        ).pack(side="bottom", pady=20)

        self.login_illustration(right)

    def login_illustration(self, parent):

        canvas = tk.Canvas(
            parent,
            bg=PRIMARY,
            highlightthickness=0
        )

        canvas.pack(fill="both", expand=True)

        def draw(event=None):

            canvas.delete("all")

            width = canvas.winfo_width()
            height = canvas.winfo_height()

            canvas.create_oval(
                width * 0.50,
                -height * 0.20,
                width * 1.30,
                height * 0.45,
                fill="#4646F4",
                outline=""
            )

            canvas.create_oval(
                -width * 0.35,
                height * 0.60,
                width * 0.45,
                height * 1.30,
                fill="#3030D8",
                outline=""
            )

            canvas.create_text(
                width * 0.10,
                height * 0.13,
                text="RIVERSIDE HEALTHCARE",
                fill="#DCDCFB",
                font=(FONT, 10, "bold"),
                anchor="nw"
            )

            canvas.create_text(
                width * 0.10,
                height * 0.20,
                text="Better care.\nSmarter management.",
                fill=WHITE,
                font=(FONT, 27, "bold"),
                anchor="nw",
                width=width * 0.80
            )

            canvas.create_text(
                width * 0.10,
                height * 0.36,
                text=(
                    "One connected platform for patients, "
                    "healthcare professionals and everyday "
                    "clinic operations."
                ),
                fill="#E1E1FF",
                font=(FONT, 12),
                anchor="nw",
                width=width * 0.80
            )

            x = width * 0.10
            y = height * 0.49

            card_width = width * 0.80
            card_height = height * 0.34

            canvas.create_rectangle(
                x,
                y,
                x + card_width,
                y + card_height,
                fill=WHITE,
                outline=""
            )

            canvas.create_text(
                x + 20,
                y + 20,
                text="Healthcare management",
                fill=TEXT,
                font=(FONT, 14, "bold"),
                anchor="nw"
            )

            labels = [
                "Patients",
                "Appointments",
                "Services"
            ]

            cell_width = (card_width - 40) / 3

            for i, label in enumerate(labels):

                left = x + 15 + i * cell_width

                canvas.create_rectangle(
                    left,
                    y + 55,
                    left + cell_width - 8,
                    y + 100,
                    fill=PRIMARY_LIGHT,
                    outline=""
                )

                canvas.create_text(
                    left + (cell_width - 8) / 2,
                    y + 77,
                    text=label,
                    fill=PRIMARY,
                    font=(FONT, 9, "bold")
                )

            chart_top = y + 120
            chart_bottom = y + card_height - 20

            chart_height = max(
                10,
                chart_bottom - chart_top
            )

            bars = [
                0.35, 0.60, 0.45,
                0.85, 0.65, 0.95, 0.75
            ]

            spacing = (card_width - 50) / len(bars)

            for i, value in enumerate(bars):

                bar_x = x + 25 + i * spacing

                canvas.create_rectangle(
                    bar_x,
                    chart_bottom - chart_height * value,
                    bar_x + spacing * 0.65,
                    chart_bottom,
                    fill=PRIMARY if i == 5 else "#C5C5FF",
                    outline=""
                )

            canvas.create_text(
                width / 2,
                height * 0.91,
                text="Designed for connected healthcare.",
                fill="#E1E1FF",
                font=(FONT, 11)
            )

        canvas.bind("<Configure>", draw)

    def show_dashboard(self):

        self.clear()

        self.root.configure(bg=BG)

        self.navigation = tk.Frame(
            self.root,
            bg=WHITE,
            padx=24,
            pady=14
        )

        self.navigation.pack(fill="x")

        self.brand(self.navigation).pack(
            side="left"
        )

        profile = tk.Frame(
            self.navigation,
            bg=WHITE
        )

        profile.pack(side="right")

        initials = "".join(
            word[0]
            for word in self.user["name"].split()[:2]
        ).upper()

        tk.Label(
            profile,
            text=initials,
            bg=PRIMARY_LIGHT,
            fg=PRIMARY,
            font=(FONT, 14, "bold"),
            padx=13,
            pady=11
        ).pack(side="left", padx=(0, 10))

        details = tk.Frame(profile, bg=WHITE)
        details.pack(side="left")

        tk.Label(
            details,
            text=self.user["name"],
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 11, "bold")
        ).pack(anchor="w")

        tk.Label(
            details,
            text=self.user["role"],
            bg=WHITE,
            fg=MUTED,
            font=(FONT, 10)
        ).pack(anchor="w")

        button(
            profile,
            "Sign out",
            self.logout,
            False
        ).pack(side="left", padx=(18, 0))

        self.menu = tk.Frame(
            self.root,
            bg=WHITE,
            padx=24,
            pady=8
        )

        self.menu.pack(fill="x")

        self.nav_buttons = {}

        module = ROLE_PAGES[self.user["role"]]

        for page in module.SECTIONS:

            label = tk.Label(
                self.menu,
                text=page,
                bg=WHITE,
                fg=MUTED,
                font=(FONT, 11, "bold"),
                padx=14,
                pady=10,
                cursor="hand2",
                takefocus=True
            )

            label.pack(
                side="left",
                padx=(0, 5)
            )

            label.bind(
                "<Button-1>",
                lambda event, p=page: self.show_page(p)
            )

            label.bind(
                "<Return>",
                lambda event, p=page: self.show_page(p)
            )

            self.nav_buttons[page] = label

        tk.Frame(
            self.root,
            bg=BORDER,
            height=1
        ).pack(fill="x")

        # Page toolbar

        toolbar = tk.Frame(
            self.root,
            bg=BG,
            padx=26,
            pady=10
        )

        toolbar.pack(fill="x")

        self.breadcrumb = tk.Label(
            toolbar,
            text="",
            bg=BG,
            fg=MUTED,
            font=(FONT, 10)
        )

        self.breadcrumb.pack(side="left")

        button(
            toolbar,
            "Refresh",
            self.refresh,
            False
        ).pack(side="right")

        tk.Label(
            toolbar,
            text=date.today().strftime("%d %B %Y"),
            bg=BG,
            fg=MUTED,
            font=(FONT, 11)
        ).pack(side="right", padx=15)

        # Scrollable content area

        container = tk.Frame(
            self.root,
            bg=BG
        )

        container.pack(
            fill="both",
            expand=True
        )

        self.canvas = tk.Canvas(
            container,
            bg=BG,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        scrollbar.pack(side="right", fill="y")

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.content = tk.Frame(
            self.canvas,
            bg=BG,
            padx=26,
            pady=10
        )

        self.content_window = self.canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )

        self.content.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(
                self.content_window,
                width=event.width
            )
        )

        self.root.bind(
            "<MouseWheel>",
            self.scroll_page
        )

        self.show_page("Overview")

    def scroll_page(self, event):

        if not hasattr(self, "canvas"):
            return

        if not self.canvas.winfo_exists():
            return

        if isinstance(event.widget, ttk.Treeview):
            return

        if isinstance(event.widget, tk.Text):
            return

        if event.delta:

            direction = -1 if event.delta > 0 else 1

            self.canvas.yview_scroll(
                direction,
                "units"
            )

    def show_page(self, page):

        if not self.user:
            return

        module = ROLE_PAGES[self.user["role"]]

        if page not in module.SECTIONS:
            return

        self.current_page = page

        for name, widget in self.nav_buttons.items():

            active = name == page

            widget.configure(
                bg=PRIMARY if active else WHITE,
                fg=WHITE if active else MUTED
            )

        self.breadcrumb.configure(
            text=f'{self.user["role"]} / {page}'
        )

        for widget in self.content.winfo_children():
            widget.destroy()

        functions = {
            "Administrator": admin.show_admin,
            "Doctor": doctor.show_doctor,
            "Receptionist": receptionist.show_receptionist,
            "Patient": patient.show_patient
        }

        try:

            functions[self.user["role"]](
                self.content,
                self.user,
                self.logic,
                page,
                self.refresh
            )

        except Exception as error:

            traceback.print_exc()

            tk.Label(
                self.content,
                text=f"Unable to load page: {error}",
                bg=BG,
                fg="#DC5262",
                font=(FONT, 12),
                wraplength=900,
                justify="left"
            ).pack(anchor="w", pady=20)

        self.canvas.yview_moveto(0)


    def refresh(self):

        self.show_page(self.current_page)


    def logout(self):

        confirmed = messagebox.askyesno(
            "Sign out",
            "Are you sure you want to sign out?"
        )

        if confirmed:

            self.root.unbind("<MouseWheel>")
            self.user = None
            self.show_login()
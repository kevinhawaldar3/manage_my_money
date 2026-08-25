import tkinter as tk
from tkinter import ttk, messagebox

import database
import theme
from models import UserProfile


class OnboardingFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.income_type = tk.StringVar(value="salary")

        tk.Label(self, text="Welcome to Manage My Money", font=theme.FONT_TITLE,
                 bg=theme.BG, fg=theme.TEXT).pack(pady=(30, 4))
        tk.Label(self, text="Let's build your budgeting plan.", font=theme.FONT_BODY,
                 bg=theme.BG, fg=theme.MUTED_TEXT).pack(pady=(0, 20))

        card = tk.Frame(self, bg=theme.CARD_BG, padx=30, pady=25)
        card.pack(padx=40, fill="x")

        tk.Label(card, text="How do you currently earn money?", font=theme.FONT_HEADING,
                 bg=theme.CARD_BG, fg=theme.TEXT).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        options = [
            ("I'm salaried", "salary"),
            ("I'm paid hourly", "hourly"),
            ("I don't have a stable income right now", "none"),
        ]
        for i, (label, value) in enumerate(options):
            tk.Radiobutton(card, text=label, variable=self.income_type, value=value,
                           command=self._refresh_inputs, font=theme.FONT_BODY,
                           bg=theme.CARD_BG, anchor="w").grid(row=1 + i, column=0, columnspan=2, sticky="w")

        self.input_area = tk.Frame(card, bg=theme.CARD_BG)
        self.input_area.grid(row=5, column=0, columnspan=2, sticky="w", pady=(15, 0))

        self.rent_var = tk.StringVar()
        self.utilities_var = tk.StringVar()
        essentials_frame = tk.Frame(card, bg=theme.CARD_BG)
        essentials_frame.grid(row=6, column=0, columnspan=2, sticky="w", pady=(15, 0))
        tk.Label(essentials_frame, text="Monthly rent ($)", bg=theme.CARD_BG,
                 font=theme.FONT_BODY).grid(row=0, column=0, sticky="w")
        tk.Entry(essentials_frame, textvariable=self.rent_var, width=12).grid(row=0, column=1, padx=8)
        tk.Label(essentials_frame, text="Monthly utilities ($)", bg=theme.CARD_BG,
                 font=theme.FONT_BODY).grid(row=1, column=0, sticky="w", pady=(6, 0))
        tk.Entry(essentials_frame, textvariable=self.utilities_var, width=12).grid(row=1, column=1, padx=8, pady=(6, 0))

        tk.Button(self, text="Build My Budget", font=theme.FONT_BODY_BOLD, bg=theme.ACCENT_COLOR,
                  fg="white", relief="flat", padx=20, pady=10, command=self._submit).pack(pady=25)
        self._refresh_inputs()

    def _refresh_inputs(self):
        for widget in self.input_area.winfo_children():
            widget.destroy()

        mode = self.income_type.get()
        if mode in ("salary", "hourly"):
            self.pay_amount_var = tk.StringVar()
            self.pay_frequency_var = tk.StringVar(value="monthly" if mode == "salary" else "biweekly")

            tk.Label(self.input_area, text="Take-home (net) pay per paycheck ($)", bg=theme.CARD_BG,
                     font=theme.FONT_BODY).grid(row=0, column=0, sticky="w")
            tk.Entry(self.input_area, textvariable=self.pay_amount_var, width=14).grid(row=0, column=1, padx=8)

            tk.Label(self.input_area, text="How often are you paid?", bg=theme.CARD_BG,
                     font=theme.FONT_BODY).grid(row=1, column=0, sticky="w", pady=(6, 0))
            ttk.Combobox(self.input_area, textvariable=self.pay_frequency_var,
                         values=["weekly", "biweekly", "semimonthly", "monthly", "annually"],
                         width=12, state="readonly").grid(row=1, column=1, padx=8, pady=(6, 0), sticky="w")

            tk.Label(self.input_area,
                     text="Use the amount that actually lands in your bank account (check a recent "
                          "pay stub or direct deposit) - not your gross wages before taxes.\n"
                          "biweekly = every 2 weeks   |   semimonthly = twice a month (e.g. 1st & 15th)",
                     font=theme.FONT_SMALL, bg=theme.CARD_BG, fg=theme.MUTED_TEXT,
                     wraplength=380, justify="left").grid(row=2, column=0, columnspan=2, sticky="w", pady=(8, 0))
        else:
            self.savings_var = tk.StringVar()
            tk.Label(self.input_area, text="Total money you currently have ($)", bg=theme.CARD_BG,
                     font=theme.FONT_BODY).grid(row=0, column=0, sticky="w")
            tk.Entry(self.input_area, textvariable=self.savings_var, width=14).grid(row=0, column=1, padx=8)

    def _submit(self):
        mode = self.income_type.get()
        try:
            rent = float(self.rent_var.get() or 0)
            utilities = float(self.utilities_var.get() or 0)
            profile = UserProfile(income_type=mode, monthly_rent=rent, monthly_utilities=utilities)

            if mode in ("salary", "hourly"):
                profile.net_pay_amount = float(self.pay_amount_var.get())
                profile.pay_frequency = self.pay_frequency_var.get()
            else:
                profile.current_total_savings = float(self.savings_var.get())

        except (ValueError, AttributeError):
            messagebox.showerror("Check your entries", "Please enter numbers only in the money fields.")
            return

        database.save_user_profile(profile)
        self.app.show_frame("Dashboard")

    def on_show(self):
        pass
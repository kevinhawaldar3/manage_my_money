import tkinter as tk
from tkinter import messagebox
from datetime import date
 
import database
import budget_engine
import categorizer
import notifier
import theme
 
 
class DashboardFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
 
        header = tk.Frame(self, bg=theme.BG)
        header.pack(fill="x", padx=30, pady=(20, 10))
        tk.Label(header, text="Manage My Money", font=theme.FONT_TITLE, bg=theme.BG, fg=theme.TEXT).pack(side="left")
        tk.Button(header, text="Settings", command=lambda: app.show_frame("Settings"),
                  relief="flat", bg=theme.CARD_BG, padx=12).pack(side="right")
        tk.Button(header, text="Connect Bank Account", command=self._connect_bank,
                  relief="flat", bg=theme.ACCENT_COLOR, fg="white", padx=12).pack(side="right", padx=8)
 
        self.banner = tk.Label(self, text="", font=theme.FONT_BODY_BOLD, bg=theme.SAVINGS_COLOR,
                                fg="white", pady=8)
        # banner is only packed on-screen when there's something to show
 
        self.body = tk.Frame(self, bg=theme.BG)
        self.body.pack(fill="both", expand=True, padx=30, pady=10)
 
        self.add_txn_bar = tk.Frame(self, bg=theme.BG)
        self.add_txn_bar.pack(fill="x", padx=30, pady=(0, 15))
        self.merchant_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        tk.Label(self.add_txn_bar, text="Log a purchase manually:", bg=theme.BG,
                 font=theme.FONT_BODY).pack(side="left")
        tk.Entry(self.add_txn_bar, textvariable=self.merchant_var, width=18).pack(side="left", padx=6)
        tk.Entry(self.add_txn_bar, textvariable=self.amount_var, width=8).pack(side="left", padx=6)
        tk.Button(self.add_txn_bar, text="Add", command=self._add_manual_transaction,
                  bg=theme.ACCENT_COLOR, fg="white", relief="flat", padx=14).pack(side="left")
 
    def on_show(self):
        self.refresh()
 
    def refresh(self):
        for widget in self.body.winfo_children():
            widget.destroy()
 
        profile = database.get_user_profile()
        if not profile:
            self.app.show_frame("Onboarding")
            return
 
        if profile.income_type == "none":
            self._render_no_income_view(profile)
        else:
            self._render_budget_view(profile)
 
    def _render_no_income_view(self, profile):
        essential_burn = profile.monthly_rent + profile.monthly_utilities
        runway = budget_engine.calculate_runway(profile.current_total_savings or 0, essential_burn)
 
        card = tk.Frame(self.body, bg=theme.CARD_BG, padx=25, pady=25)
        card.pack(fill="x", pady=10)
        tk.Label(card, text="No stable income mode", font=theme.FONT_HEADING,
                 bg=theme.CARD_BG, fg=theme.TEXT).pack(anchor="w")
        tk.Label(card, text=f"Total money on hand: ${(profile.current_total_savings or 0):,.2f}",
                 font=theme.FONT_BODY, bg=theme.CARD_BG).pack(anchor="w", pady=(10, 0))
        tk.Label(card, text=f"Monthly essentials (rent + utilities): ${essential_burn:,.2f}",
                 font=theme.FONT_BODY, bg=theme.CARD_BG).pack(anchor="w")
 
        if runway:
            tk.Label(card, text=f"Estimated runway: about {runway['months']} months "
                                 f"({runway['weeks']} weeks) at this burn rate.",
                     font=theme.FONT_BODY_BOLD, bg=theme.CARD_BG, fg=theme.DANGER_COLOR).pack(anchor="w", pady=(10, 0))
        else:
            tk.Label(card, text="Add your monthly rent/utilities in Settings to see a runway estimate.",
                     font=theme.FONT_BODY, bg=theme.CARD_BG, fg=theme.MUTED_TEXT).pack(anchor="w", pady=(10, 0))
 
        tk.Label(self.body, text="Once you have income again, update it in Settings and your "
                                  "full 50/30/20 budget will come back automatically.",
                 font=theme.FONT_SMALL, bg=theme.BG, fg=theme.MUTED_TEXT,
                 wraplength=700, justify="left").pack(anchor="w", pady=15)
 
    def _render_budget_view(self, profile):
        income = budget_engine.monthly_income_from_profile(profile)
        split = budget_engine.calculate_50_30_20(income)
        weekly_wants = budget_engine.weekly_wants_allowance(split["wants"])
        spent_wants_week = database.get_wants_spent_this_week()
 
        today = date.today()
        month_txns = database.get_transactions(
            start_date=today.replace(day=1).isoformat(), end_date=today.isoformat()
        )
        spent_needs = (sum(t.amount for t in month_txns if t.category == "needs")
                       + profile.monthly_rent + profile.monthly_utilities)
        spent_savings = sum(t.amount for t in month_txns if t.category == "savings")
        spent_wants_month = sum(t.amount for t in month_txns if t.category == "wants")
 
        tk.Label(self.body, text=f"Monthly income: ${income:,.2f}", font=theme.FONT_HEADING,
                 bg=theme.BG, fg=theme.TEXT).pack(anchor="w", pady=(0, 10))
 
        self._budget_row("Needs (50%)", theme.NEEDS_COLOR, split["needs"], spent_needs,
                          "Rent, utilities, groceries, gas, and other essentials.")
        self._budget_row("Savings (30%)", theme.SAVINGS_COLOR, split["savings"], spent_savings,
                          "Move this into a savings account at the start of the month.")
        self._budget_row("Wants (20%)", theme.WANTS_COLOR, split["wants"], spent_wants_month,
                          f"Weekly allowance: ${weekly_wants:,.2f}  |  Spent this week: ${spent_wants_week:,.2f}")
 
    def _budget_row(self, label, color, budget_amount, spent_amount, subtitle):
        card = tk.Frame(self.body, bg=theme.CARD_BG, padx=20, pady=15)
        card.pack(fill="x", pady=6)
 
        top = tk.Frame(card, bg=theme.CARD_BG)
        top.pack(fill="x")
        tk.Label(top, text=label, font=theme.FONT_BODY_BOLD, bg=theme.CARD_BG, fg=color).pack(side="left")
        tk.Label(top, text=f"${spent_amount:,.2f} / ${budget_amount:,.2f}", font=theme.FONT_BODY,
                 bg=theme.CARD_BG, fg=theme.TEXT).pack(side="right")
 
        pct = min(spent_amount / budget_amount, 1.0) if budget_amount else 0
        bar_bg = tk.Frame(card, bg="#E5E7EB", height=14)
        bar_bg.pack(fill="x", pady=(8, 4))
        bar_fg_color = theme.DANGER_COLOR if spent_amount > budget_amount else color
        bar_fg = tk.Frame(bar_bg, bg=bar_fg_color, height=14, width=max(int(pct * 700), 2))
        bar_fg.place(x=0, y=0)
 
        tk.Label(card, text=subtitle, font=theme.FONT_SMALL, bg=theme.CARD_BG, fg=theme.MUTED_TEXT).pack(anchor="w")
 
    def _add_manual_transaction(self):
        merchant = self.merchant_var.get().strip()
        try:
            amount = float(self.amount_var.get())
        except ValueError:
            messagebox.showerror("Check the amount", "Enter a numeric dollar amount.")
            return
        if not merchant:
            messagebox.showerror("Missing merchant", "Enter where the purchase was made.")
            return
 
        result = categorizer.categorize_transaction(merchant, amount)
        database.add_transaction(
            date_str=date.today().isoformat(), merchant=merchant, amount=amount,
            category=result["category"], subcategory=result["subcategory"],
            is_subscription=result["is_subscription"], source="manual",
        )
 
        if result["category"] == "wants":
            profile = database.get_user_profile()
            income = budget_engine.monthly_income_from_profile(profile)
            weekly_allowance = budget_engine.weekly_wants_allowance(
                budget_engine.calculate_50_30_20(income)["wants"]
            )
            remaining = weekly_allowance - database.get_wants_spent_this_week()
            if remaining >= 0:
                notifier.notify_wants_purchase(merchant, amount, remaining, weekly_allowance)
            else:
                notifier.notify_wants_over_budget(remaining)
 
        self.merchant_var.set("")
        self.amount_var.set("")
        self.refresh()
 
    def _connect_bank(self):
        try:
            import link_server
            link_server.start_link_flow()
        except Exception as e:
            messagebox.showerror("Can't start bank connection", str(e))
 
    def show_in_app_banner(self, title, message):
        self.banner.config(text=f"{title}: {message}")
        self.banner.pack(fill="x", before=self.body)
        self.after(6000, lambda: self.banner.pack_forget())
 

import tkinter as tk
from tkinter import ttk, messagebox
 
import database
import config
import theme
 
 
class SettingsFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
 
        header = tk.Frame(self, bg=theme.BG)
        header.pack(fill="x", padx=30, pady=20)
        tk.Label(header, text="Settings", font=theme.FONT_TITLE, bg=theme.BG, fg=theme.TEXT).pack(side="left")
        tk.Button(header, text="Back to Dashboard", relief="flat", bg=theme.CARD_BG,
                  command=lambda: app.show_frame("Dashboard")).pack(side="right")
 
        self.body = tk.Frame(self, bg=theme.BG)
        self.body.pack(fill="both", expand=True, padx=30)
 
        self._build_api_keys_section()
        self._build_subscriptions_section()
 
    def on_show(self):
        self._refresh_subscription_list()
 
    def _build_api_keys_section(self):
        card = tk.Frame(self.body, bg=theme.CARD_BG, padx=20, pady=15)
        card.pack(fill="x", pady=10)
        tk.Label(card, text="Plaid API Keys (input here)",
                 font=theme.FONT_BODY_BOLD, bg=theme.CARD_BG).pack(anchor="w")
        tk.Label(card, text="These are only saved on this computer using the `keyring` library",
                 font=theme.FONT_SMALL, bg=theme.CARD_BG, fg=theme.MUTED_TEXT,
                 wraplength=700, justify="left").pack(anchor="w", pady=(2, 10))
 
        row = tk.Frame(card, bg=theme.CARD_BG)
        row.pack(fill="x")
        self.client_id_var = tk.StringVar(value=config.get_plaid_client_id() or "")
        self.secret_var = tk.StringVar(value=config.get_plaid_secret() or "")
        tk.Label(row, text="Client ID", bg=theme.CARD_BG).grid(row=0, column=0, sticky="w")
        tk.Entry(row, textvariable=self.client_id_var, width=30).grid(row=0, column=1, padx=8)
        tk.Label(row, text="Secret", bg=theme.CARD_BG).grid(row=1, column=0, sticky="w", pady=(6, 0))
        tk.Entry(row, textvariable=self.secret_var, width=30, show="*").grid(row=1, column=1, padx=8, pady=(6, 0))
 
        tk.Button(card, text="Save Keys Securely", bg=theme.ACCENT_COLOR, fg="white", relief="flat",
                  command=self._save_keys).pack(anchor="w", pady=(10, 0))
 
    def _save_keys(self):
        try:
            config.save_plaid_credentials(self.client_id_var.get().strip(), self.secret_var.get().strip())
            messagebox.showinfo("Saved", "Your Plaid API keys were saved securely on this device.")
        except Exception as e:
            messagebox.showerror("Couldn't save keys", str(e))
 
    def _build_subscriptions_section(self):
        card = tk.Frame(self.body, bg=theme.CARD_BG, padx=20, pady=15)
        card.pack(fill="x", pady=10)
        tk.Label(card, text="Subscriptions (gym, streaming, etc.)", font=theme.FONT_BODY_BOLD,
                 bg=theme.CARD_BG).pack(anchor="w")
 
        self.sub_list_frame = tk.Frame(card, bg=theme.CARD_BG)
        self.sub_list_frame.pack(fill="x", pady=(10, 10))
 
        form = tk.Frame(card, bg=theme.CARD_BG)
        form.pack(fill="x")
        self.new_sub_name = tk.StringVar()
        self.new_sub_amount = tk.StringVar()
        self.new_sub_cycle = tk.StringVar(value="monthly")
        self.new_sub_category = tk.StringVar(value="wants")
 
        tk.Entry(form, textvariable=self.new_sub_name, width=18).grid(row=0, column=0, padx=4)
        tk.Entry(form, textvariable=self.new_sub_amount, width=8).grid(row=0, column=1, padx=4)
        ttk.Combobox(form, textvariable=self.new_sub_cycle, values=["monthly", "annual"],
                     width=9, state="readonly").grid(row=0, column=2, padx=4)
        ttk.Combobox(form, textvariable=self.new_sub_category, values=["needs", "wants"],
                     width=8, state="readonly").grid(row=0, column=3, padx=4)
        tk.Button(form, text="Add Subscription", bg=theme.ACCENT_COLOR, fg="white", relief="flat",
                  command=self._add_subscription).grid(row=0, column=4, padx=4)
 
    def _refresh_subscription_list(self):
        for widget in self.sub_list_frame.winfo_children():
            widget.destroy()
        subs = database.get_subscriptions()
        if not subs:
            tk.Label(self.sub_list_frame, text="No subscriptions added yet.", bg=theme.CARD_BG,
                     fg=theme.MUTED_TEXT).pack(anchor="w")
        for sub in subs:
            row = tk.Frame(self.sub_list_frame, bg=theme.CARD_BG)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{sub.name} - ${sub.amount:.2f}/{sub.billing_cycle} ({sub.category})",
                     bg=theme.CARD_BG).pack(side="left")
            tk.Button(row, text="Remove", relief="flat", fg=theme.DANGER_COLOR, bg=theme.CARD_BG,
                      command=lambda sid=sub.id: self._remove_subscription(sid)).pack(side="right")
 
    def _add_subscription(self):
        try:
            amount = float(self.new_sub_amount.get())
        except ValueError:
            messagebox.showerror("Check the amount", "Enter a numeric dollar amount.")
            return
        name = self.new_sub_name.get().strip()
        if not name:
            messagebox.showerror("Missing name", "Enter a subscription name.")
            return
        database.add_subscription(name, amount, self.new_sub_cycle.get(), self.new_sub_category.get())
        self.new_sub_name.set("")
        self.new_sub_amount.set("")
        self._refresh_subscription_list()
 
    def _remove_subscription(self, sub_id):
        database.delete_subscription(sub_id)
        self._refresh_subscription_list()
 

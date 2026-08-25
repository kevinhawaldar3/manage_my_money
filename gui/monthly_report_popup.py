import tkinter as tk
from datetime import date
 
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
 
import database
import theme
 
 
def show_monthly_report(app, month_label=None):
    today = date.today()
    year, month = today.year, today.month
    summary = database.get_monthly_summary(year, month)
 
    win = tk.Toplevel(app)
    win.title(f"Monthly Report - {month_label or today.strftime('%B %Y')}")
    win.configure(bg=theme.BG)
    win.geometry("640x520")
 
    tk.Label(win, text=f"Where your money went - {month_label or today.strftime('%B %Y')}",
             font=theme.FONT_HEADING, bg=theme.BG, fg=theme.TEXT).pack(pady=(15, 5))
 
    wants_rows = [r for r in summary if r["category"] == "wants"]
 
    if wants_rows:
        labels = [r["subcategory"] for r in wants_rows]
        values = [r["total"] for r in wants_rows]
 
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.bar(labels, values, color=theme.WANTS_COLOR)
        ax.set_ylabel("Spent ($)")
        ax.set_title("Non-essential (wants) spending by category")
        fig.tight_layout()
 
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10)
 
        biggest = max(wants_rows, key=lambda r: r["total"])
        tip = (f"Your biggest non-essential category was '{biggest['subcategory']}' "
               f"at ${biggest['total']:.2f}. Trimming this is the fastest way to free up "
               f"extra money next month.")
    else:
        tip = "No non-essential spending was logged this month - nice work staying on budget!"
 
    tk.Label(win, text=tip, font=theme.FONT_BODY, bg=theme.BG, fg=theme.TEXT,
             wraplength=560, justify="left").pack(padx=20, pady=15)
 
    tk.Button(win, text="Close", command=win.destroy, bg=theme.ACCENT_COLOR, fg="white",
              relief="flat", padx=16, pady=6).pack(pady=(0, 15))

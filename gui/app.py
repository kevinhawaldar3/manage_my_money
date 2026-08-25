import tkinter as tk
 
import database
import theme
from shared_state import notification_queue, monthly_report_queue, link_result_queue
from gui.onboarding_frame import OnboardingFrame
from gui.dashboard_frame import DashboardFrame
from gui.settings_frame import SettingsFrame
from gui.monthly_report_popup import show_monthly_report
 
 
class ManageMyMoneyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Manage My Money")
        self.geometry("900x650")
        self.configure(bg=theme.BG)
        self.minsize(760, 560)
 
        self.container = tk.Frame(self, bg=theme.BG)
        self.container.pack(fill="both", expand=True)
 
        self.frames = {}
        self._build_frames()
 
        profile = database.get_user_profile()
        self.show_frame("Dashboard" if profile else "Onboarding")
 
        self.after(1000, self._poll_background_queues)
 
    def _build_frames(self):
        for FrameClass, name in [
            (OnboardingFrame, "Onboarding"),
            (DashboardFrame, "Dashboard"),
            (SettingsFrame, "Settings"),
        ]:
            frame = FrameClass(self.container, self)
            self.frames[name] = frame
            frame.place(relwidth=1, relheight=1)
 
    def show_frame(self, name):
        frame = self.frames[name]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()
 
    def _poll_background_queues(self):
        while not notification_queue.empty():
            note = notification_queue.get()
            self.frames["Dashboard"].show_in_app_banner(note["title"], note["message"])
 
        while not link_result_queue.empty():
            link_result_queue.get()
            self.frames["Dashboard"].refresh()
 
        while not monthly_report_queue.empty():
            report = monthly_report_queue.get()
            show_monthly_report(self, report["month"])
 
        self.after(1000, self._poll_background_queues)
 

"""
Entry Point
Run with: python main.py
"""


import database
from scheduler import start_background_scheduler
from gui.app import ManageMyMoneyApp

def main():
    database.init_db()
    start_background_scheduler()
    app = ManageMyMoneyApp()
    app.mainloop()

if __name__ == "__main__":
    main()
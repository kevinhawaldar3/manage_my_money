from shared_state import notification_queue

APP_TITLE = "Manage My Money"

try:
    from plyer import notification as _os_notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False

def _send(title, message):
    if PLYER_AVAILABLE:
        try:
            _os_notification.notify(title=title, message=message, app_name=APP_TITLE, timeout=10)
        except Exception:
            pass
    notification_queue.put({"title": title, "message": message})

def notify_wants_purchase(merchant, amount, remaining_this_week, weekly_allowance):
    _send(
        "Non-essential purchase logged",
        f"{merchant}: -${amount:.2f}. You have ${remaining_this_week:.2f} left of your "
        f"${weekly_allowance:.2f} weekly fun-money budget.",
    )

def notify_wants_over_budget(remaining_this_week):
    _send(
        "You're over your weekly budget",
        f"You've gone ${abs(remaining_this_week):.2f} over your fun-money budget this week. "
        f"Consider slowing down on non-essential purchases until next week.",
    )

def notify_month_start(savings_amount, needs_amount, rent, utilities):
    _send(
        "New month, new budget!",
        f"This month: move ${savings_amount:.2f} into savings, and set aside ${needs_amount:.2f} "
        f"for needs (rent ${rent:.2f} + utilities ${utilities:.2f} + groceries/gas).",
    )

def notify_runway_warning(weeks_left):
    _send(
        "Runway check-in",
        f"At your current spending, your savings should cover about {weeks_left:.1f} more weeks "
        f"of essential expenses.",
    )

def notify_monthly_report_ready():
    _send("Your monthly report is ready", "Open Manage My Money to see where your money went last month.")
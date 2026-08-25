import threading
import time
from datetime import date, timedelta

import schedule

import database
import budget_engine
import categorizer
import notifier
import plaid_service
from shared_state import monthly_report_queue

def _apply_subscriptions_for_month():
    today = date.today()
    for sub in database.get_subscription():
        if sub.billing_cycle == "monthly" or (sub.billing_cycle == "annual" and today.month == 1):
            database.add_transaction(
                date=today.isoformat(),
                merchant=sub.name,
                amount=sub.amount,
                category=sub.category,
                subcategory="subscription",
                is_subscription=True,
                source="subscription",
            )

def _start_of_month_job():
    if date.today().day != 1:
        return
    profile = database.get_user_profile()
    if not profile or profile.income_type == "none":
        return
    income = budget_engine.monthly_income(profile)
    split = budget_engine.calculate_budget(income)
    _apply_subscriptions_for_month()
    notifier.notify_month_start(split["savings"], split["needs"], profile.monthly_rent, profile.monthly_utilities)

def _end_of_month_job():
    if date.today().day != 1:
        return
    yesterday = date.today() - timedelta(days=1)
    monthly_report_queue.put({"month": yesterday.strftime("%B %Y")})
    notifier.notify_monthly_report_ready()

def _check_wants_budget_and_notify():
    profile = database.get_user_profile()
    if not profile:
        return
    income = budget_engine.monthly_income(profile)
    wants_budget = budget_engine.calculate_budget(income)["wants"]
    allowance = budget_engine.weekly_wants_allowance(wants_budget)
    remaining = allowance - database.get_wants_spent_this_week()
    if remaining >= 0:
        notifier.notify_wants_purchase(merchant, amount, remaining, allowance)
    else:
        notifier.notify_wants_over_budget(remaining)

def _sync_transactions_job():
    if not plaid_service.get_saved_access_token():
        return
    today = date.today()
    start = today - timedelta(days=2)  # small overlap so nothing slips through
    try:
        new_txns = plaid_service.fetch_transactions(start, today)
    except Exception:
        return
    for txn in new_txns:
        if database.transaction_exists(txn["date"], txn["merchant"], txn["amount"]):
            continue
        result = categorizer.categorize_transaction(txn["merchant"], txn["amount"])
        database.add_transaction(
            date_str=txn["date"], merchant=txn["merchant"], amount=txn["amount"],
            category=result["category"], subcategory=result["subcategory"],
            is_subscription=result["is_subscription"], source="plaid",
        )
        if result["category"] == "wants":
            _check_wants_budget_and_notify(txn["merchant"], txn["amount"])
 
def start_background_scheduler():
    schedule.every().day.at("08:00").do(_start_of_month_job)
    schedule.every().day.at("09:00").do(_end_of_month_job)
    schedule.every(15).minutes.do(_sync_transactions_job)
 
    def _loop():
        while True:
            schedule.run_pending()
            time.sleep(30)
 
    thread = threading.Thread(target=_loop, daemon=True)
    thread.start()

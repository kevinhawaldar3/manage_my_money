import sqlite3
from datetime import date, timedelta
from contextlib import contextmanager

import config
from models import UserProfile, Transaction, Subscription


@contextmanager
def _conn():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with _conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                income_type TEXT,
                net_pay_amount REAL,
                pay_frequency TEXT,
                monthly_rent REAL,
                monthly_utilities REAL,
                current_total_savings REAL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                merchant TEXT,
                amount REAL,
                category TEXT,
                subcategory TEXT,
                is_subscription INTEGER,
                source TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                amount REAL,
                billing_cycle TEXT,
                category TEXT,
                billing_day INTEGER
            )
        """)


def save_user_profile(profile: UserProfile):
    with _conn() as conn:
        conn.execute("DELETE FROM user_profile WHERE id = 1")
        conn.execute(
            """INSERT INTO user_profile
               (id, income_type, net_pay_amount, pay_frequency,
                monthly_rent, monthly_utilities, current_total_savings)
               VALUES (1, ?, ?, ?, ?, ?, ?)""",
            (profile.income_type, profile.net_pay_amount, profile.pay_frequency,
             profile.monthly_rent, profile.monthly_utilities, profile.current_total_savings),
        )


def get_user_profile():
    with _conn() as conn:
        row = conn.execute("SELECT * FROM user_profile WHERE id = 1").fetchone()
        if not row:
            return None
        return UserProfile(
            income_type=row["income_type"],
            net_pay_amount=row["net_pay_amount"],
            pay_frequency=row["pay_frequency"],
            monthly_rent=row["monthly_rent"] or 0.0,
            monthly_utilities=row["monthly_utilities"] or 0.0,
            current_total_savings=row["current_total_savings"],
        )


def add_transaction(date_str, merchant, amount, category, subcategory, is_subscription=False, source="manual"):
    with _conn() as conn:
        conn.execute(
            """INSERT INTO transactions
               (date, merchant, amount, category, subcategory, is_subscription, source)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (date_str, merchant, amount, category, subcategory, int(is_subscription), source),
        )


def transaction_exists(date_str, merchant, amount):
    with _conn() as conn:
        row = conn.execute(
            "SELECT 1 FROM transactions WHERE date = ? AND merchant = ? AND amount = ?",
            (date_str, merchant, amount),
        ).fetchone()
        return row is not None


def get_transactions(start_date=None, end_date=None):
    with _conn() as conn:
        if start_date and end_date:
            rows = conn.execute(
                "SELECT * FROM transactions WHERE date BETWEEN ? AND ? ORDER BY date DESC",
                (start_date, end_date),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM transactions ORDER BY date DESC").fetchall()
        return [
            Transaction(
                id=r["id"], date=r["date"], merchant=r["merchant"], amount=r["amount"],
                category=r["category"], subcategory=r["subcategory"],
                is_subscription=bool(r["is_subscription"]), source=r["source"],
            )
            for r in rows
        ]


def get_wants_spent_this_week():
    today = date.today()
    start_of_week = (today - timedelta(days=today.weekday())).isoformat()
    with _conn() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM transactions "
            "WHERE category = 'wants' AND date >= ?",
            (start_of_week,),
        ).fetchone()
        return row["total"]


def get_monthly_summary(year, month):
    prefix = f"{year:04d}-{month:02d}"
    with _conn() as conn:
        rows = conn.execute(
            "SELECT subcategory, category, SUM(amount) as total FROM transactions "
            "WHERE date LIKE ? GROUP BY subcategory, category ORDER BY total DESC",
            (f"{prefix}%",),
        ).fetchall()
        return [{"subcategory": r["subcategory"], "category": r["category"], "total": r["total"]} for r in rows]


def add_subscription(name, amount, billing_cycle, category, billing_day=1):
    with _conn() as conn:
        conn.execute(
            "INSERT INTO subscriptions (name, amount, billing_cycle, category, billing_day) "
            "VALUES (?, ?, ?, ?, ?)",
            (name, amount, billing_cycle, category, billing_day),
        )


def get_subscriptions():
    with _conn() as conn:
        rows = conn.execute("SELECT * FROM subscriptions").fetchall()
        return [
            Subscription(
                id=r["id"], name=r["name"], amount=r["amount"], billing_cycle=r["billing_cycle"],
                category=r["category"], billing_day=r["billing_day"],
            )
            for r in rows
        ]


def delete_subscription(sub_id):
    with _conn() as conn:
        conn.execute("DELETE FROM subscriptions WHERE id = ?", (sub_id,))
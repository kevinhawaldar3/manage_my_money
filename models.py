from dataclasses import dataclass
from typing import Optional


@dataclass
class UserProfile:
    income_type: str  # "salary", "hourly", or "none"
    net_pay_amount: Optional[float] = None   # take-home (net) pay per pay period
    pay_frequency: Optional[str] = None        # "weekly", "biweekly", "semimonthly", "monthly", "annually"
    monthly_rent: float = 0.0
    monthly_utilities: float = 0.0
    current_total_savings: Optional[float] = None  # only used when income_type == "none"


@dataclass
class Transaction:
    id: Optional[int]
    date: str            # ISO format YYYY-MM-DD
    merchant: str
    amount: float
    category: str         # "needs", "savings", or "wants"
    subcategory: str       # e.g. "groceries", "dining", "gas", "entertainment", "subscription"
    is_subscription: bool = False
    source: str = "manual"  # "manual", "plaid", "mock", or "subscription"


@dataclass
class Subscription:
    id: Optional[int]
    name: str
    amount: float
    billing_cycle: str   # "monthly" or "annual"
    category: str          # "needs" or "wants"
    billing_day: int = 1
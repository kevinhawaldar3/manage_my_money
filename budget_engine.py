WEEKS_PER_MONTH = 52 / 12  # ~4.33 average weeks in a month

PAY_FREQUENCY_MULTIPLIERS = {
    "weekly": 52 / 12,
    "biweekly": 26 / 12,
    "semimonthly": 2,
    "monthly": 1,
    "annually": 1 / 12,
}


def monthly_income_from_profile(profile):
    """Converts take-home pay (at whatever frequency it's received) into a monthly figure."""
    if profile is None or profile.income_type == "none":
        return 0.0
    if not profile.net_pay_amount or not profile.pay_frequency:
        return 0.0
    multiplier = PAY_FREQUENCY_MULTIPLIERS.get(profile.pay_frequency)
    if not multiplier:
        return 0.0
    return profile.net_pay_amount * multiplier


def calculate_50_30_20(monthly_income):
    return {
        "needs": round(monthly_income * 0.50, 2),
        "savings": round(monthly_income * 0.30, 2),
        "wants": round(monthly_income * 0.20, 2),
    }


def weekly_wants_allowance(monthly_wants_budget):
    return round(monthly_wants_budget / WEEKS_PER_MONTH, 2)


def calculate_runway(total_money, monthly_essential_burn):
    """
    For the "no stable income" path: given a lump sum of money and a monthly
    essential burn rate (rent + utilities, at minimum), estimate how many
    months/weeks that money will last.
    """
    if not monthly_essential_burn or monthly_essential_burn <= 0:
        return None
    months = total_money / monthly_essential_burn
    weeks = months * WEEKS_PER_MONTH
    return {"months": round(months, 1), "weeks": round(weeks, 1)}
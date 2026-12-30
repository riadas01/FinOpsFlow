from calendar import monthrange
from datetime import date
from decimal import Decimal, ROUND_CEILING
from app.analytics import daily, money

def status(db, month, budget):
    first = date.fromisoformat(month + "-01")
    budget = Decimal(budget)
    if not budget.is_finite() or budget <= 0:
        raise ValueError("budget must be a positive number")
    days = monthrange(first.year, first.month)[1]
    rows = [(d, v) for d, v in daily(db) if (d.year, d.month) == (first.year, first.month)]
    actual = sum((v for _, v in rows), Decimal(0))
    result = {"actual": str(money(actual)), "remaining": str(money(budget - actual)),
              "overspent": actual > budget, "projected": None, "exhaustion_day": None}
    if rows:
        # Assumption: data covers the month from day 1 to the last billed day.
        average = actual / rows[-1][0].day
        result["projected"] = str(money(average * days))
        if average > 0:
            day = int((budget / average).to_integral_value(ROUND_CEILING))
            result["exhaustion_day"] = day if day <= days else None
    return result

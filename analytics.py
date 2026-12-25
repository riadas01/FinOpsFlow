from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

def money(x): return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)

def totals(db, group):
    if group not in {"service", "provider", "account", "month"}: raise ValueError("Invalid group")
    col = "substr(day,1,7)" if group == "month" else group
    out = defaultdict(Decimal)
    for k, c in db.execute(f"SELECT {col}, cost FROM billing"): out[k] += Decimal(c)
    return {k: money(v) for k, v in sorted(out.items())}

def daily(db, service=None):
    out = defaultdict(Decimal)
    for d, s, c in db.execute("SELECT day, service, cost FROM billing"):
        if service in (None, s): out[date.fromisoformat(d)] += Decimal(c)
    if not out: return []
    # Assumption: a date with no billing rows means zero spend.
    start, end = min(out), max(out)
    return [(start + timedelta(i), out.get(start + timedelta(i), Decimal(0))) for i in range((end - start).days + 1)]

def unit_cost(total, units):
    if units < 0: raise ValueError("units cannot be negative")
    return None if units == 0 else (Decimal(total) / Decimal(units)).quantize(Decimal("0.000001"))
